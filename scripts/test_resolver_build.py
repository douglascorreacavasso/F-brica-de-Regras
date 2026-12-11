import tempfile, unittest, pathlib, subprocess
from resolver_build import resolve, PROFILES
class TestResolver(unittest.TestCase):
 def test_all_paths(self):
  # Enumerate every failure/success combination across two runtimes and two profiles.
  for mask in range(16):
   with tempfile.TemporaryDirectory() as d:
    calls=[]
    def run(py,profile,dest):
     i=len(calls); calls.append((py,profile,dest));
     if not mask&(1<<i): raise subprocess.CalledProcessError(1,['pip'])
     return dest/'env'/'python'
    result,log=resolve(['3.11','3.12'],d,run)
    index=next((i for i in range(4) if mask&(1<<i)),None)
    self.assertEqual(len(log),4 if index is None else index+1)
    self.assertEqual(result is not None,index is not None)
    self.assertEqual(len({x[2] for x in calls}),len(calls))
 def test_timeout_and_missing(self):
  with tempfile.TemporaryDirectory() as d:
   errors=iter([FileNotFoundError('runtime'),subprocess.TimeoutExpired('pip',1),RuntimeError('smoke'),ValueError('json')])
   def run(*a):raise next(errors)
   result,log=resolve(['3.11','3.12'],d,run);self.assertIsNone(result);self.assertEqual(len(log),4)
if __name__=='__main__':unittest.main()
