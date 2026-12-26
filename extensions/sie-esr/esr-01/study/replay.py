"""Clean replay into a fresh temporary workspace. Requires Python 3.12 and NumPy."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,shutil,subprocess,json,hashlib,os,gzip
from concurrent.futures import ThreadPoolExecutor

here=Path(__file__).resolve().parent
def execute(src,out):
    if not __debug__:raise RuntimeError('Run without -O')
    def run(script,*args):
        subprocess.run([sys.executable,'-B',script,str(out),*args],cwd=src,check=True,
           env=dict(os.environ, PYTHONHASHSEED='1901', PYTHONDONTWRITEBYTECODE='1', PYTHONPATH='',
                    OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', OMP_NUM_THREADS='1'))
    run('design.py')
    for n in ('cases.jsonl.gz','stimuli.jsonl.gz'):
        assert (out/n).read_bytes()==(src/n).read_bytes(),n
    # replay with response code given the unlabelled file only, identical to first run
    sandbox=src/'unlabelled'
    sandbox.mkdir()
    shutil.copyfile(out/'stimuli.jsonl.gz',sandbox/'stimuli.jsonl.gz')
    subprocess.run([sys.executable,'-B','simulate.py',str(sandbox)],
        cwd=src,check=True,env=dict(os.environ,PYTHONHASHSEED='1901',PYTHONPATH=''))
    for f in ['predictions.csv','predictions.sha256','encoding.json']:
        shutil.move(sandbox/f,out/f)
    with ThreadPoolExecutor(max_workers=4) as pool:
        tasks=[pool.submit(run,'reference.py',s) for s in ('171','284')]
        tasks.extend([pool.submit(run,f) for f in ('score.py','audit.py','scales.py')])
        for task in tasks:task.result()
    run('review.py')

def main():
    if not __debug__:raise RuntimeError('Run without -O')
    with TemporaryDirectory() as fresh:
        src=Path(fresh)
        for filename in here.iterdir():
            if filename.is_file() and filename.suffix in ('.py','.npz','.json','.txt','.sha256','.gz') or filename.name in ('LICENSE','PROTOCOL.md'):
                shutil.copyfile(filename,src/filename.name)
        shutil.copytree(here/'preflight',src/'preflight')
        out=src/'rebuilt'
        execute(src,out)
        expect=here/'output'
        names=[x.name for x in sorted(expect.iterdir()) if x.is_file()]
        assert set(names)=={x.name for x in out.iterdir()}
        for n in names:
            if (expect/n).read_bytes()!=(out/n).read_bytes():
                raise ValueError('Replay mismatch '+n)
        print('Identical files on clean replay',len(names),*names)
if __name__=='__main__':main()
