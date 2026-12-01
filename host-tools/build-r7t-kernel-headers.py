"""Export real phase-three kernel UAPI headers before a prebuilt-kernel build."""
from datetime import datetime, timezone
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

PUBLIC_REVISION = 'c3c788a48836f195aeb70e464bee310feb655dd8'
EXPECTED_INPUT_MANIFEST = 'e718120ef5feccb11b2f36f697d5c78fc986934795abaaf98579953c7bb33cb8'
EXPECTED_BACKPORT = '17486901c02a959805c7e8ca3009b4ed6ba1db8f9f341cdc5ffacb15c181fbe7'
EXPECTED_CONFIG = '154d9d50786686fa44d22c54df69cbb8518fe16c7419813fc4ab368e71ffdfc0'
EXPECTED_PREBUILT = '3051a7565afccaa84fb8d1055aa309d0b1b644beba1d6c74ff1137a4f78a780e'
EXPECTED_FULL_SOURCE_MANIFEST = '30a87d632fc95e6db8476d796f41fefa875c2742430d94bf03e1206cf7987dee'
EXPECTED_FULL_SOURCE_ORIGIN = 'afd3e7d34c1060f39e18e0e0b489ac1539c6e56ed36ee7ea91f2204386b12936'
EXPECTED_FULL_SOURCE_VERIFIER = 'eedc0af9c43df1ac4ad924f9739e6c022f136be181e0c5221d73ff94d3af6bac'
EXPECTED_CANONICAL_SOURCE = '12b59e51f8bcae461018a5dcd795592a7b45a25e37795ae1d06fb24965c79fab'
REQUIRED_HEADERS = ['sound/asound.h', 'asm/ioctl.h', 'asm/types.h',
                    'asm/posix_types.h', 'linux/types.h', 'asm-generic/ioctl.h']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_sha(path, expected):
    actual = sha(path)
    if actual != expected:
        raise ValueError('SHA-256 mismatch: ' + str(path) + ' actual=' + actual)
    return actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-inputs-only', action='store_true', help='Read-only complete source/config verification while a product build is active')
    parser.add_argument('--report-dir', type=Path, help='Keep isolated verification evidence outside the current build reports')
    options = parser.parse_args()
    root = Path(os.environ.get('R7T_BUILD_ROOT', str(Path.home() / 'oppo-r7t-cm13-probe'))).resolve()
    artifacts = Path(os.environ.get('R7T_ARTIFACTS_ROOT', str(Path(__file__).resolve().parent))).resolve()
    report_root = (options.report_dir or artifacts).resolve()
    report_root.mkdir(parents=True, exist_ok=True)
    source = Path(os.environ.get('R7T_KERNEL_HEADERS_SOURCE', str(Path.home() / 'r7t-kernel-xperms-20261130/src'))).resolve()
    kernel_out = Path(os.environ.get('R7T_KERNEL_HEADERS_BUILD_DIR', str(source.parent / 'out'))).resolve()
    system_out = Path(os.environ.get('R7T_SYSTEM_OUT_DIR', str(root / 'out-full'))).resolve()
    target = system_out / 'target/product/R7t/obj/KERNEL_OBJ/usr'
    gcc = Path(os.environ.get('R7T_GCC_ROOT', str(Path.home() / 'r7t-kernel-work/gcc49'))).resolve()
    bc = Path(os.environ.get('R7T_KERNEL_BC_BIN', str(Path.home() / 'r7t-kernel-work/bc/usr/bin'))).resolve()
    selection = json.loads((artifacts / 'phase3-kernel-integration.json').read_text())['selection']
    if selection['kernel_config_sha256'] != EXPECTED_CONFIG or selection['packed_kernel_sha256'] != EXPECTED_PREBUILT:
        raise ValueError('Phase-three kernel selection does not match this header exporter')
    config_sha = require_sha(kernel_out / '.config', EXPECTED_CONFIG)
    prebuilt_sha = require_sha(root / 'device/oppo/R7t/prebuilt/kernel-xperms-packed', EXPECTED_PREBUILT)
    commit = None
    diff_sha = None
    if (source / '.git').exists():
        commit = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
        diff = subprocess.check_output(['git', '-C', str(source), 'diff', '--binary', 'HEAD'])
        diff_sha = hashlib.sha256(diff).hexdigest()
    manifest_path = artifacts / 'kernel-header-complete-input-SHA256SUMS'
    require_sha(manifest_path, EXPECTED_INPUT_MANIFEST)
    expected_input_sha = dict((line.split('  ', 1)[1], line.split('  ', 1)[0])
                              for line in manifest_path.read_text().splitlines())
    input_sha = {}
    for name, expected in expected_input_sha.items():
        relative = Path(name)
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('Invalid public header input path: ' + name)
        input_sha[name] = require_sha(source / relative, expected)
    if input_sha != expected_input_sha:
        raise ValueError('Current UAPI/export files differ from the fixed public kernel archive')
    actual_make_inputs = {str(path.relative_to(source)) for path in source.rglob('*')
                          if path.is_file() and (path.name in ('Makefile', 'Kbuild') or path.suffix == '.mk')
                          and '.git' not in path.relative_to(source).parts}
    expected_make_inputs = {name for name in expected_input_sha
                            if Path(name).name in ('Makefile', 'Kbuild') or Path(name).suffix == '.mk'}
    if actual_make_inputs != expected_make_inputs:
        raise ValueError('Recursive Make/Kbuild inputs differ from the complete public manifest')
    require_sha(artifacts / 'kernel-xperms/r7t-3.10-android-m-xperms.patch', EXPECTED_BACKPORT)
    env = dict(os.environ)
    env['PATH'] = str(bc) + ':' + env.get('PATH', '/usr/bin:/bin')
    history = report_root / 'kernel-header-build-history' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
    history.mkdir(parents=True)
    identity_directory = artifacts / 'kernel-source-identity/public-source-check-20261130-1'
    full_source_manifest = identity_directory / 'expected-kernel-source-sha256.json'
    full_source_origin = identity_directory / 'source-origin.json'
    verifier = artifacts / 'kernel-source-identity/tool-snapshot/verify-kernel-source-identity.py'
    require_sha(full_source_manifest, EXPECTED_FULL_SOURCE_MANIFEST)
    require_sha(full_source_origin, EXPECTED_FULL_SOURCE_ORIGIN)
    require_sha(verifier, EXPECTED_FULL_SOURCE_VERIFIER)
    source_identity_report = history / 'full-source-verification.json'
    subprocess.run([sys.executable, str(verifier), 'verify', '--manifest', str(full_source_manifest),
                    '--source-root', str(source), '--report', str(source_identity_report)], check=True)
    source_identity = json.loads(source_identity_report.read_text())
    if (source_identity['expected_count'] != 48819
            or source_identity['actual_canonical_source_sha256'] != EXPECTED_CANONICAL_SOURCE):
        raise ValueError('Complete public source plus backport identity differs from the accepted kernel source')
    inputs_report = {'scope': 'Read-only complete kernel source/config/prebuilt gate before headers_install',
                     'full_source_manifest_sha256': EXPECTED_FULL_SOURCE_MANIFEST,
                     'source_origin_sha256': EXPECTED_FULL_SOURCE_ORIGIN,
                     'public_revision': PUBLIC_REVISION,
                     'source_files': source_identity['expected_count'],
                     'canonical_source_sha256': EXPECTED_CANONICAL_SOURCE,
                     'header_export_input_files': len(input_sha),
                     'recursive_make_kbuild_inputs': len(actual_make_inputs),
                     'config_sha256': config_sha, 'prebuilt_sha256': prebuilt_sha,
                     'locked_backport_patch_sha256': EXPECTED_BACKPORT,
                     'observed_git_diff_sha256': diff_sha,
                     'git_metadata_required': False,
                     'source_identity_report': str(source_identity_report), 'device_operations': 'none'}
    inputs_text = json.dumps(inputs_report, indent=2) + '\n'
    (history / 'input-verification.json').write_text(inputs_text)
    (report_root / 'kernel-headers-input-verification.json').write_text(inputs_text)
    if options.verify_inputs_only:
        print(json.dumps(inputs_report))
        return 0
    exports = {}
    rc = 0
    for arch, build_dir, output, cross in [
            ('arm64', kernel_out, target, gcc / 'bin/aarch64-linux-android-'),
            ('arm', system_out / 'target/product/R7t/obj_arm/KERNEL_HEADER_BUILD',
             system_out / 'target/product/R7t/obj_arm/KERNEL_OBJ/usr',
             root / 'prebuilts/gcc/linux-x86/arm/arm-linux-androideabi-4.9/bin/arm-linux-androideabi-')]:
        build_dir.mkdir(parents=True, exist_ok=True)
        command = ['make', '-C', str(source), 'O=' + str(build_dir), 'ARCH=' + arch,
                   'TARGET_PRODUCT=full_oppo6752_15011', 'CROSS_COMPILE=' + str(cross),
                   'HOSTCFLAGS=-O2 -fcommon -std=gnu89', 'INSTALL_HDR_PATH=' + str(output), 'headers_install']
        with (history / (arch + '-build.log')).open('w') as log:
            process = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in process.stdout:
                log.write(line)
                print(line, end='', flush=True)
            rc = process.wait()
        exports[arch] = {'argv': command, 'exitcode': rc, 'target': str(output), 'build': str(build_dir)}
        if rc:
            break
        for name in REQUIRED_HEADERS:
            if not (output / 'include' / name).is_file() or (output / 'include' / name).stat().st_size == 0:
                raise ValueError('headers_install omitted a required real header: ' + arch + '/' + name)
        header_sha = {str(p.relative_to(output)): sha(p) for p in sorted((output / 'include').rglob('*')) if p.is_file()}
        manifest = ''.join(value + '  ' + name + '\n' for name, value in sorted(header_sha.items()))
        (history / (arch + '-headers-SHA256SUMS')).write_text(manifest)
        (report_root / ('kernel-headers-' + arch + '-SHA256SUMS')).write_text(manifest)
        exports[arch].update({'exported_files': len(header_sha),
                             'headers': sum(name.endswith('.h') for name in header_sha),
                             'header_manifest_sha256': hashlib.sha256(manifest.encode()).hexdigest(),
                             'required_headers_sha256': {name: sha(output / 'include' / name) for name in REQUIRED_HEADERS}})
    report = {'scope': 'Real headers_install for the selected prebuilt kernel; no device operation',
              'source': str(source), 'observed_local_snapshot_commit': commit, 'kernel_out': str(kernel_out),
              'public_revision': PUBLIC_REVISION, 'public_input_manifest_sha256': EXPECTED_INPUT_MANIFEST,
              'public_input_manifest': manifest_path.name,
              'recursive_make_kbuild_inputs': len(actual_make_inputs),
              'full_source_identity': inputs_report,
              'actual_backport_diff_sha256': diff_sha,
              'locked_backport_patch_sha256': EXPECTED_BACKPORT,
              'git_metadata_required': False,
              'local_snapshot_commit_required': False,
              'system_header_target': str(target), 'config_sha256': config_sha,
              'prebuilt_sha256': prebuilt_sha, 'export_input_sha256': input_sha,
              'host_compiler': subprocess.check_output(['cc', '--version'], env=env, text=True),
              'exports': exports, 'history': str(history), 'exitcode': rc,
              'selected_kernel_unchanged': sha(root / 'device/oppo/R7t/prebuilt/kernel-xperms-packed') == prebuilt_sha,
              'config_unchanged': sha(kernel_out / '.config') == config_sha,
              'runtime_audio_tested': False}
    text = json.dumps(report, indent=2) + '\n'
    (history / 'build.json').write_text(text)
    (report_root / 'kernel-headers-build.json').write_text(text)
    if not report['selected_kernel_unchanged'] or not report['config_unchanged']:
        raise ValueError('Header export unexpectedly changed the selected kernel/config')
    print(json.dumps({'exitcode': rc, 'headers': {arch: item.get('headers') for arch, item in exports.items()},
                      'report': 'kernel-headers-build.json'}))
    return rc


if __name__ == '__main__':
    sys.exit(main())
