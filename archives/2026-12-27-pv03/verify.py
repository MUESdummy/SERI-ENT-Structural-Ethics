"""Offline package audit. Does not call a model or use the network."""
import hashlib,json,subprocess,os,sys
from pathlib import Path
root=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
def call(name,*args,capture=False):
 return subprocess.run([sys.executable,'-IB',name+'.py',*args],check=True,cwd=root,capture_output=capture)
def check(a,b):
 assert json.loads(a.read_bytes())==json.loads(b.read_bytes()),a.name
def main():
 if not __debug__:raise RuntimeError("Please enable Python assertions")
 for line in (root/'SHA256SUMS').read_text().splitlines():
  h,p=line.split('  ',1)
  assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
 print('Inventory verified',flush=True)
 call('files')
 call('tests')
 count=call('paths',capture=True)
 record=json.loads((root/'token-audit.json').read_bytes())
 assert json.loads(count.stdout)['counts']==record['counts']
 call('recount')
 call('analysis')
 call('timeaudit')
 check(root/'computed/timeaudit.json',root/'timeaudit.json')
 call('sensitivity')
 call('common')
 call('coldcheck')
 check(root/'computed/coldcheck.json',root/'coldcheck.json')
 check(root/'computed/common.json',root/'common.json')
 check(root/'computed/exact.json',root/'exact.json')
 check(root/'computed/results.json',root/'results.json')
 assert (root/'computed/scores.csv').read_bytes()==(root/'scores.csv').read_bytes()
 check(root/'recount.json',root/'independent.json')
 call('earlier',*(['--replay'] if '--replay' in sys.argv else []))
 check(root/'earlier/recount.json',root/'computed/earlier.json')
 print('Verified observed decisions, independent counts, intervals, signed scores and earlier data.')
if __name__=='__main__':main()
