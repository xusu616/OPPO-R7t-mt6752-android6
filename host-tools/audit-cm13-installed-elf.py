"""Check actual installed R7t blobs and ELF dependencies in a complete system tree."""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
from r7t_library_selection import REPLACED, digest as small_digest, load_acceptance
from r7t_camera_selection import ADDED as CAMERA_ADDED, load_camera_acceptance, verify_installed_camera


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def readelf(*arguments):
    return subprocess.run(["readelf", "-W", *map(str, arguments)], check=True,
                          capture_output=True, text=True).stdout


def cstring(data, offset):
    if not 0 <= offset < len(data):
        raise ValueError("ELF string offset is outside its string table")
    end = data.find(b"\0", offset)
    if end < 0:
        raise ValueError("Unterminated ELF string")
    return data[offset:end].decode("utf-8")


def sections(data, bits):
    shoff = struct.unpack_from("<Q" if bits == 64 else "<I", data, 40 if bits == 64 else 32)[0]
    entry_size, count, strings_index = struct.unpack_from("<HHH", data, 58 if bits == 64 else 46)
    if shoff == 0 or count == 0 or strings_index >= count:
        raise ValueError("ELF section headers need separate analysis")
    layout = "<IIQQQQIIQQ" if bits == 64 else "<IIIIIIIIII"
    if entry_size < struct.calcsize(layout) or shoff + entry_size * count > len(data):
        raise ValueError("Truncated ELF section table")
    headers = [struct.unpack_from(layout, data, shoff + entry_size * i) for i in range(count)]

    def payload(header):
        offset, size = header[4:6]
        if offset + size > len(data):
            raise ValueError("Truncated ELF section")
        return data[offset:offset + size]

    strings = payload(headers[strings_index])
    wanted = {".dynsym", ".dynstr", ".gnu.version", ".gnu.version_d", ".gnu.version_r"}
    return {name: {"bytes": payload(header), "entry_size": header[9]}
            for header in headers if (name := cstring(strings, header[0])) in wanted}


def version_tables(table):
    strings = table.get(".dynstr", {}).get("bytes", b"")
    definitions, needs, needed_files = {}, {}, []
    data = table.get(".gnu.version_d", {}).get("bytes", b"")
    offset = 0
    while offset < len(data):
        version, flags, index, count, hash_value, auxiliary, next_entry = struct.unpack_from("<HHHHIII", data, offset)
        if version != 1 or count == 0:
            raise ValueError("Unsupported ELF version definition")
        name_offset = struct.unpack_from("<I", data, offset + auxiliary)[0]
        if not flags & 1:  # VER_FLG_BASE is the file identity, never a symbol version.
            definitions[index] = (cstring(strings, name_offset), hash_value)
        if next_entry == 0:
            break
        offset += next_entry
    data = table.get(".gnu.version_r", {}).get("bytes", b"")
    offset = 0
    while offset < len(data):
        version, count, file_offset, auxiliary, next_entry = struct.unpack_from("<HHIII", data, offset)
        if version != 1:
            raise ValueError("Unsupported ELF version requirement")
        needed_files.append(cstring(strings, file_offset))
        position = offset + auxiliary
        for _ in range(count):
            hash_value, _, index, name_offset, following = struct.unpack_from("<IHHII", data, position)
            needs[index & 0x7fff] = (cstring(strings, name_offset), hash_value)
            position += following
        if next_entry == 0:
            break
        offset += next_entry
    return definitions, needs, needed_files


def unresolved_version_targets(consumer, direct_children):
    # M VersionTracker checks every vn_file before relocating symbols. These
    # are SONAME identities of direct children, even for weak-only imports.
    sonames = {child["soname"] for child in direct_children if child["soname"] is not None}
    return [name for name in consumer["version_needed_files"] if name not in sonames]


def library_search_directories(system, names):
    directories, records = [], []
    for name in names:
        directory = system / name
        if not directory.resolve().is_relative_to(system):
            raise ValueError("External explicit library search directory: " + str(directory))
        if not directory.exists():
            records.append({"path": name, "present": False})
            continue
        if not directory.is_dir():
            raise ValueError("Explicit library search path is not a directory: " + str(directory))
        records.append({"path": name, "present": True})
        directories.append(directory)
    return directories, records


def provides(provider, name, requested_version):
    candidates = provider["exported"].get(name, [])
    if not provider["has_versym"]:
        return bool(candidates)
    if requested_version is None:
        return any(not hidden for _, hidden in candidates)
    # The selected M bionic requests GLOBAL (1) if this provider has no
    # matching version definition. An existing definition requires its index.
    wanted = next((index for index, value in provider["version_definitions"].items()
                   if value == requested_version), 1)
    return any(index == wanted for index, _ in candidates)


def elf(path):
    data = path.read_bytes()
    header = data[:20]
    if not header.startswith(b"\x7fELF"):
        return None
    if len(header) != 20 or header[4] not in {1, 2} or header[5] != 1:
        raise ValueError("Unsupported ELF header: " + str(path))
    bits = 32 if header[4] == 1 else 64
    if struct.unpack_from("<H", header, 18)[0] != (40 if bits == 32 else 183):
        raise ValueError("Non-ARM installed ELF: " + str(path))
    dynamic = readelf("--dynamic", path)
    needed = re.findall(r"\(NEEDED\).*?\[([^\]]+)\]", dynamic)
    sonames = re.findall(r"\(SONAME\).*?\[([^\]]*)\]", dynamic)
    if len(sonames) > 1:
        raise ValueError("Multiple ELF SONAME entries require separate loader analysis")
    paths = re.findall(r"\((?:RPATH|RUNPATH)\).*?\[([^\]]*)\]", dynamic)
    table = sections(data, bits)
    definitions, needs_by_index, needed_files = version_tables(table)
    exported, required = {}, set()
    symbols = table.get(".dynsym", {}).get("bytes", b"")
    strings = table.get(".dynstr", {}).get("bytes", b"")
    entry_size = 24 if bits == 64 else 16
    if symbols and (table[".dynsym"]["entry_size"] != entry_size or len(symbols) % entry_size):
        raise ValueError("Unsupported ELF dynamic symbol entry size")
    count = len(symbols) // entry_size
    version_data = table.get(".gnu.version", {}).get("bytes")
    if version_data is not None and len(version_data) != count * 2:
        raise ValueError("ELF symbol version table does not cover its dynamic symbols")
    for number in range(count):
        if bits == 64:
            name_offset, info, other, section_index, _, _ = struct.unpack_from("<IBBHQQ", symbols, number * entry_size)
        else:
            name_offset, _, _, info, other, section_index = struct.unpack_from("<IIIBBH", symbols, number * entry_size)
        binding = info >> 4
        if binding not in {1, 2}:
            continue
        name = cstring(strings, name_offset)
        raw_version = struct.unpack_from("<H", version_data, number * 2)[0] if version_data is not None else 1
        index, hidden = raw_version & 0x7fff, bool(raw_version & 0x8000)
        if section_index == 0 and binding == 1:
            requested = None
            if index > 1:
                requested = needs_by_index.get(index, definitions.get(index))
                if requested is None:
                    raise ValueError("Undefined ELF symbol has an unknown version index")
            required.add((name, requested))
        elif section_index != 0 and (other & 3) in {0, 3}:
            exported.setdefault(name, []).append((index, hidden))
    return {"bits": bits, "needed": needed, "rpaths": paths,
            "soname": sonames[0] if sonames else None, "version_needed_files": needed_files,
            "exported": exported, "required": required, "has_versym": version_data is not None,
            "version_definitions": definitions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--system", required=True, type=Path)
    parser.add_argument("--product-out", required=True, type=Path, help="Actual build output used to prove the five source-library installations")
    parser.add_argument("--artifacts", required=True, type=Path)
    parser.add_argument("--vendor-plan", required=True, type=Path)
    parser.add_argument("--camera-acceptance", type=Path,
                        help="Explicit final phase-five acceptance for the six modified and two added camera owners")
    parser.add_argument("--library-dir-32", required=True, action="append",
                        help="Ordered search directory relative to system; repeat in verified linker order")
    parser.add_argument("--library-dir-64", required=True, action="append")
    parser.add_argument("--process-target-sdk", type=int, default=10000,
                        help="Native default of the selected M platform is 10000; legacy app SONAME fallback is outside this check")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.process_target_sdk <= 22:
        raise ValueError("Legacy app target SDK SONAME fallback needs a separate process loader analysis")
    if args.output.exists():
        raise FileExistsError("Preserve previous installed-ELF evidence")
    system = args.system.resolve(strict=True)
    product = args.product_out.resolve(strict=True)
    if system != (product / "system").resolve(strict=True):
        raise ValueError("The system tree must be the supplied actual product output")
    acceptance_path = load_acceptance(args.artifacts)
    acceptance = json.loads(acceptance_path.read_text())
    search, search_records = {}, {}
    for bits, names in ((32, args.library_dir_32), (64, args.library_dir_64)):
        search[bits], search_records[bits] = library_search_directories(system, names)
    cache = {}
    for path in sorted(system.rglob("*")):
        if not path.is_file():
            continue
        if not path.resolve().is_relative_to(system):
            raise ValueError("Installed file resolves outside the system tree: " + str(path))
        info = elf(path)
        if info is not None:
            cache[path] = info
    installed, errors = [], []
    plan = json.loads(args.vendor_plan.read_text())
    camera_selected, camera_installed = {}, []
    if args.camera_acceptance:
        _, camera_selected = load_camera_acceptance(args.artifacts, args.camera_acceptance, plan, elf)
        camera_installed, camera_errors = verify_installed_camera(system, camera_selected, cache)
        errors.extend(camera_errors)
    elif any((system / name.removeprefix("system/")).exists() for name in CAMERA_ADDED):
        raise ValueError("Camera bridge installation requires explicit reviewed camera acceptance")
    for entry in plan["entries"]:
        destination = entry["destination"]
        if not destination.startswith("system/"):
            raise ValueError("Unexpected C.01 installation destination: " + destination)
        path = system / destination.removeprefix("system/")
        if not path.is_file():
            errors.append({"path": destination, "error": "required C.01 installation missing"})
            continue
        sha = digest(path)
        replaced = entry["source_path"] in REPLACED
        if replaced:
            bits = entry["metadata"]["elf"]["bits"]
            object_directory = product / ("obj_arm" if bits == 32 else "obj")
            name = path.name
            linked = object_directory / "SHARED_LIBRARIES" / (name.removesuffix(".so") + "_intermediates/LINKED") / name
            stripped = object_directory / "lib" / name
            if (not linked.is_file() or digest(linked) != acceptance["linked_output_sha256"][entry["source_path"]]
                    or not stripped.is_file() or digest(stripped) != sha):
                errors.append({"path": destination, "error": "source-library installation does not match the reviewed LINKED and actual STRIP outputs"})
        camera = destination in camera_selected
        if not replaced and not camera and sha != entry["metadata"]["sha256"]:
            errors.append({"path": destination, "error": "preserved C.01 bytes changed"})
        original_elf = entry["metadata"].get("elf")
        if original_elf and (path not in cache or cache[path]["bits"] != original_elf["bits"]):
            errors.append({"path": destination, "error": "installed architecture differs from C.01"})
        installed.append({"path": destination, "sha256": sha, "source_owner_selected": replaced,
                          "camera_owner_selected": camera})
    closures = []
    for root, root_info in list(cache.items()):
        visited = set()
        queue = deque([root])
        missing_libraries = []
        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            visited.add(current)
            info = cache[current]
            if info["rpaths"]:
                errors.append({"path": str(current.relative_to(system)),
                               "error": "explicit ELF rpath requires separate loader analysis", "rpaths": info["rpaths"]})
            direct_children = []
            for name in info["needed"]:
                if Path(name).name != name:
                    raise ValueError("Non-SONAME dependency requires explicit loader analysis: " + name)
                found = next((directory / name for directory in search[root_info["bits"]]
                              if (directory / name).is_file()), None)
                if found is None:
                    missing_libraries.append({"consumer": str(current.relative_to(system)), "needed": name})
                else:
                    if not found.resolve().is_relative_to(system):
                        raise ValueError("Dependency resolves outside the system tree")
                    if found not in cache:
                        cache[found] = elf(found)
                    if cache[found] is None or cache[found]["bits"] != root_info["bits"]:
                        errors.append({"path": str(found.relative_to(system)), "error": "dependency ELF class mismatch"})
                    else:
                        direct_children.append(cache[found])
                        queue.append(found)
            for name in unresolved_version_targets(info, direct_children):
                errors.append({"path": str(current.relative_to(system)),
                               "error": "VERNEED target does not match a resolved direct child SONAME",
                               "verneed_target": name,
                               "direct_child_sonames": [child["soname"] for child in direct_children]})
        available = {}
        for current in visited:
            for name in cache[current]["exported"]:
                available.setdefault(name, []).append(cache[current])
        missing_symbols = []
        for current in sorted(visited):
            for name, version in sorted(cache[current]["required"], key=lambda item: (item[0], item[1] or ("", 0))):
                if any(provides(provider, name, version) for provider in available.get(name, [])):
                    continue
                missing_symbols.append({"consumer": str(current.relative_to(system)),
                                        "symbol": name, "version": version})
        closures.append({"root": str(root.relative_to(system)), "bits": root_info["bits"],
                         "library_count": len(visited), "missing_libraries": missing_libraries,
                         "missing_global_symbols": missing_symbols})
    passed = not errors and all(not row["missing_libraries"] and not row["missing_global_symbols"] for row in closures)
    report = {"system": str(system), "search_directories": {str(bits): [str(p.relative_to(system)) for p in paths]
               for bits, paths in search.items()}, "c01_installed_files": installed, "installation_errors": errors,
              "requested_search_directories": {str(bits): records for bits, records in search_records.items()},
              "elf_count": len(cache), "closures": closures, "passed": passed, "device_operations": "none",
              "source_owner_acceptance_sha256": small_digest(acceptance_path),
              "camera_owner_acceptance_sha256": small_digest(args.camera_acceptance) if args.camera_acceptance else None,
              "camera_installed_files": camera_installed,
              "version_lookup_source_commit": "3a461fe0e6c0686a76f17ad3d37127293be543c8",
              "process_target_sdk": args.process_target_sdk,
              "scope": "Actual installed bytes, ISA, explicit DT_NEEDED search and global/versioned symbol coverage for target SDK >22. Process-global load order, legacy app SONAME fallback, dlopen/dlsym, C++ layout, Binder protocol and hardware behavior are not simulated."}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"elf_count": len(cache), "c01_installed_files": len(installed), "passed": passed,
                      "installation_errors": len(errors), "output": str(args.output)}))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
