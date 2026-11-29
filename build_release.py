from pathlib import Path
import argparse
import hashlib
import json
import os
import tempfile
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'src'))
from app_version import VERSION
from release_updates import valid_repository, version_tuple


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repository', default=None)
    parser.add_argument('--installer', action='store_true')
    args = parser.parse_args()
    if sys.platform != 'win32':
        raise SystemExit('Build the Windows executable on Windows.')
    version_tuple(VERSION)
    if args.repository is not None:
        if not valid_repository(args.repository):
            raise SystemExit('Repository must look like OWNER/REPO.')
        (ROOT/'src'/'release_config.json').write_text(json.dumps({'repository':args.repository},indent=2),encoding='utf-8')
    subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--clean','FischPull.spec'],cwd=ROOT,check=True)
    dist = ROOT/'dist'
    with tempfile.TemporaryDirectory(prefix='FischPull-check-') as folder:
        env = dict(os.environ, LOCALAPPDATA=folder)
        result = subprocess.run([str(dist/'FischPull.exe'),'--self-test'], env=env, timeout=45)
        if result.returncode:
            log = Path(folder)/'FischPull'/'FischPull_error.txt'
            detail = log.read_text(encoding='utf-8') if log.exists() else 'No runtime error log was produced.'
            raise SystemExit('Frozen-app dependency test failed:\n'+detail)
    if args.installer:
        candidates = [Path(r'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'), Path(r'C:\Program Files (x86)\Inno Setup 7\ISCC.exe')]
        compiler = shutil.which('ISCC.exe') or next((str(p) for p in candidates if p.exists()),None)
        if not compiler:
            raise SystemExit('Portable EXE built. Install Inno Setup to also build an installer.')
        subprocess.run([compiler, '/DAppVersion='+VERSION, str(ROOT/'installer.iss')],check=True)
    with (dist/'SHA256SUMS.txt').open('w',encoding='utf-8') as out:
        for path in sorted(dist.glob('*.exe')):
            out.write(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')
    freeze = subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True)
    (dist/'BUILD_DEPENDENCIES.txt').write_text(freeze,encoding='utf-8')
    print('Built version',VERSION,'in',dist)


if __name__=='__main__':
    main()
