"""Regenerate the locked study in a fresh temporary directory with standard Python."""
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import subprocess,sys,os,shutil,hashlib
HERE=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(path.read_bytes()).digest()

def main():
    if not __debug__:raise RuntimeError('Python optimization disables verification')
    with TemporaryDirectory() as tmp:
        src=Path(tmp)
        for file in HERE.glob('*.py'):shutil.copyfile(file,src/file.name)
        for file in ['LICENSE','PROTOCOL.md','FROZEN.sha256']:shutil.copyfile(HERE/file,src/file)
        def run(*cmd,base=src):
            subprocess.run([sys.executable,'-B',*cmd],cwd=base,env=dict(os.environ,PYTHONPATH='',PYTHONHASHSEED='7183'),check=True)
        run('design.py','inputs')
        for line in (src/'FROZEN.sha256').read_text().splitlines():
            h,p=line.split('  ')
            assert sha(src/p).hex()==h,p
        clean=src/'stimuli'
        clean.mkdir()
        for f in ('policy.py','run.py','sie.py','inputs/panels.jsonl.gz'):
            shutil.copyfile(src/f,clean/Path(f).name)
        run('run.py','panels.jsonl.gz','../output',base=clean)
        for f in (src/'inputs').iterdir():
            shutil.copyfile(f,src/'output'/f.name)
        with ThreadPoolExecutor(max_workers=3) as jobs:
            todos=[jobs.submit(run,file,'output') for file in ('score.py','audit.py','verify_inputs.py')]
            for task in todos:task.result()
        run('verify_results.py','output')
        expected=sorted(f.name for f in (HERE/'output').iterdir())
        assert expected==sorted(f.name for f in (src/'output').iterdir())
        for f in expected:assert sha(src/'output'/f)==sha(HERE/'output'/f),f
        print('Verified byte-identical replay',len(expected),'files',*expected)
if __name__=='__main__':main()
