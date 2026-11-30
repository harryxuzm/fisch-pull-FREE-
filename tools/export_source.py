"""Regenerate the single-file reading copy from the current Git working tree."""
import ast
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
    version_tree=ast.parse((ROOT/'src'/'app_version.py').read_text(encoding='utf-8'))
    version=next(ast.literal_eval(node.value) for node in version_tree.body
                 if isinstance(node,ast.Assign) and any(isinstance(target,ast.Name) and target.id=='VERSION' for target in node.targets))
    divider='='*80
    header=('FISCH PULL — COMPLETE SOURCE IN ONE FILE\n'
            f'Version: {version}\n'
            'Repository: https://github.com/harryxuzm/fisch-pull-FREE-\n'
            'License: MIT (full text included below)\n\n'
            'This is a reading copy, not a runnable Python script.\n'
            'Use the original repository layout to run or build the app.\n'
            'PNG regression fixtures are available separately in tests/fixtures/.\n\n'
            'Included text files:\n'+'\n'.join(name for name,_ in files)+'\n\n')
    body='\n'.join(f'{divider}\nFILE: {name}\n{divider}\n{text.rstrip()}\n{divider}\nEND FILE: {name}\n{divider}\n' for name,text in files)
    (ROOT/OUTPUT).write_text(header+body,encoding='utf-8')
    print(f'Exported {len(files)} text files to {OUTPUT}')

if __name__=='__main__':main()
