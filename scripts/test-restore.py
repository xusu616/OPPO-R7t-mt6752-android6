import importlib.util,io,tarfile,tempfile,unittest,os
from pathlib import Path
s=importlib.util.spec_from_file_location('restore',Path(__file__).with_name('restore-handoff.py')); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class RestoreTest(unittest.TestCase):
 def test_preserves_checked_link_spelling_and_execute_bits(self):
  with tempfile.TemporaryDirectory() as root:
   b=io.BytesIO()
   with tarfile.open(fileobj=b,mode='w') as t:
    f=tarfile.TarInfo('platform/script.sh'); f.mode=0o755; f.size=1; t.addfile(f,io.BytesIO(b'x'))
    l=tarfile.TarInfo('platform/dirlink'); l.type=tarfile.SYMTYPE; l.linkname='../artifacts/'; t.addfile(l)
   b.seek(0)
   with tarfile.open(fileobj=b) as t: t.extractall(root,filter=m.safe_filter)
   self.assertEqual(os.readlink(Path(root)/'platform/dirlink'),'../artifacts/')
   self.assertEqual((Path(root)/'platform/script.sh').stat().st_mode&0o777,0o755)
 def test_rejects_escape_and_special_file(self):
  with tempfile.TemporaryDirectory() as root:
   l=tarfile.TarInfo('link'); l.type=tarfile.SYMTYPE; l.linkname='../../outside'
   with self.assertRaises(tarfile.FilterError): m.safe_filter(l,root)
   d=tarfile.TarInfo('device'); d.type=tarfile.CHRTYPE
   with self.assertRaises(tarfile.FilterError): m.safe_filter(d,root)
if __name__=='__main__': unittest.main()
