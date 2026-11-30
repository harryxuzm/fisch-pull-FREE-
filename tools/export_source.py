"""Regenerate the single-file reading copy from the current Git working tree."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = 'FischPull_FULL_SOURCE.txt'

def main():
    names = subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
    files=[]
    for name in sorted(set(names)):
        if name == OUTPUT or name.endswith('.png'):
            continue
        path=ROOT/name
        if path.is_file():
            files.append((name,path.read_text(encoding='utf-8')))
    divider='='*80
    header=('FISCH PULL — COMPLETE SOURCE IN ONE FILE\n'
            'Version: 1.2.0 — ALSO ADDED A MENU TO SELECT WHAT HARPOON GUN U WANT TO USE\n'
            'Repository: https://github.com/harryxuzm/fisch-pull-FREE-\n'
            'License: MIT (full text included below)\n\n'
            'This is a reading copy, not a runnable Python script.\n'
            'Use the original repository layout to run or build the app.\n'
            'PNG regression fixtures are available separately in tests/fixtures/crystal.\n\n'
            'Included text files:\n'+'\n'.join(name for name,_ in files)+'\n\n')
    body='\n'.join(f'{divider}\nFILE: {name}\n{divider}\n{text.rstrip()}\n{divider}\nEND FILE: {name}\n{divider}\n' for name,text in files)
    (ROOT/OUTPUT).write_text(header+body,encoding='utf-8')
    print(f'Exported {len(files)} text files to {OUTPUT}')

if __name__=='__main__':main()
