from pathlib import Path
root = Path(SPECPATH)
a = Analysis([str(root/'src'/'main.py')], pathex=[str(root/'src')],
             binaries=[], datas=[(str(root/'src'/'release_config.json'), '.')],
             hiddenimports=[], hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name='FischPull',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False, disable_windowed_traceback=False, argv_emulation=False,
          target_arch=None, codesign_identity=None, entitlements_file=None)
