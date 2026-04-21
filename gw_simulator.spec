# -*- mode: python -*-

block_cipher = None


a = Analysis(['gw_server.py'],
             pathex=['C:\\Users\\ELEMINHPJ\\Prj_Bticino\\iot_gateway_server'],
             binaries=None,
             hiddenimports=['_cffi_backend', 'zeroconf._utils.ipaddress','zeroconf._handlers.answers'],
             hookspath=[],
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher)
pyz = PYZ(a.pure, a.zipped_data,
             cipher=block_cipher)
exe = EXE(pyz,
          a.scripts,
          a.binaries,
          a.zipfiles,
          a.datas,
          name='gw_server',
          debug=False,
          strip=False,
          upx=True,
          console=True )