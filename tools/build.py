"""Build the portable Windows release from a clean checkout.

Supply the exact Python embeddable archive documented in BUILD.md.
All player-facing files are selected explicitly. Nothing is read from Steam,
the user's Documents folder or a previously installed map.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote
from zipfile import ZipFile, ZipInfo, ZIP_STORED, ZIP_DEFLATED
from io import BytesIO

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Backrooms data'
LAUNCHER = "Mirror's Edge - Backrooms.exe"
NAME = 'Mirrors-Edge-Backrooms-v14.0.0-Windows-x64'
FOLDER = "Mirror's Edge - Backrooms"
MAP = 'BR_Vacancy_p.me1'
RUNTIME_SHA = '52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964'
RUNTIME_URL = 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-embed-amd64.zip'
SCRIPTS = """
annex arrivals ascent bore branches checks coplanar crossings departures
downstairs east fixtures generate guide hallways holiday interior kismet
landmarks lateral layout links loft machinery me1 misplaced palette polytrim
relay relief rooms scene section sideways spaceplan street suite surface swing
terrain threshold upstairs vacancy variations wings
""".split()
FILES = ['Backrooms.ico', 'Arch.png', 'Finishes.dat', 'Build notes.txt']
DLLS = 'python.exe python314.dll vcruntime140.dll vcruntime140_1.dll LICENSE.txt'.split()
MANAGED = ['Launcher.cs', 'Session.cs']
EMBED = 'python314.zip'
GENERATOR = 'generate.py'

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def checked(command, **kwargs):
    return subprocess.run([str(arg) for arg in command], check=True, **kwargs)

def put(z, name, contents, compressed=True):
    # Consistent timestamps, no NTFS attributes, comments or host paths.
    info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
    info.create_system = 0
    info.external_attr = 0x20
    z.writestr(info, contents, ZIP_DEFLATED if compressed else ZIP_STORED, 6)

def runtime(package, target):
    if digest(package) != RUNTIME_SHA:
        raise ValueError('Unexpected Python archive. See BUILD.md for the official download and SHA-256.')
    target.mkdir()
    with ZipFile(package) as z:
        for key in DLLS:
            (target / key).write_bytes(z.read(key))
        # Keep the official bytecode. Omit the interactive documentation,
        # which the level generator does not use.
        with ZipFile(BytesIO(z.read(EMBED))) as lib, ZipFile(target / EMBED, 'w') as out:
            for key in sorted(lib.namelist()):
                if not key.startswith('pydoc_data/') and key.endswith('.pyc'):
                    put(out, key, lib.read(key))
    (target / 'python314._pth').write_bytes(b'python314.zip\r\n.\r\n..\r\n')
    return target / 'python.exe'

def guide_files(source):
    page = (source / 'Play guide.html').read_text(encoding='utf8')
    paths = [unquote(x) for x in re.findall(r'(?:src|href)="([^"]+)"', page)]
    seeds = set()
    pictures = set()
    for path in paths:
        if path.startswith(('https://', '#')):
            continue
        match = re.fullmatch(r'(?:Backrooms data/Plans/v14/)?Floor plan - (\d{6})\.html', path)
        if match:
            seeds.add(int(match[1]))
        elif re.fullmatch(r'Backrooms data/[\w -]+\.png', path):
            pictures.add(Path(path).name)
        elif path not in ('Backrooms data/Build notes.txt', 'Backrooms data/Backrooms.ico','Backrooms data/Runtime/LICENSE.txt'):
            raise ValueError('Unexpected guide dependency '+path)
    if 417017 not in seeds or len(seeds)!=28 or len(pictures)!=47:
        raise ValueError('Check the guide index and update the expected public examples.')
    return sorted(pictures), sorted(seeds)

def compile_exe(csc, sources, target, icon=None):
    args = [csc,'/nologo','/target:winexe' if icon else '/target:exe','/platform:anycpu',
            '/debug-','/optimize+','/codepage:65001','/reference:System.Windows.Forms.dll',
            '/reference:System.Drawing.dll','/out:'+str(target)]
    if icon:
        args.append('/win32icon:'+str(icon))
    checked(args + list(sources), cwd=DATA)

def build(out, python_archive, cxx, csc):
    if os.name!='nt':
        raise RuntimeError('The launcher and native lighting tool must be built on Windows.')
    if out.exists() and any(out.iterdir()):
        raise FileExistsError('Choose a new or empty build directory.')
    if digest(python_archive)!=RUNTIME_SHA:
        raise ValueError('The Python package checksum is incorrect.')
    out.mkdir(parents=True,exist_ok=True)
    root=out/FOLDER
    kit=root/DATA.name
    kit.mkdir(parents=True)
    pics,seeds=guide_files(ROOT)
    for filename in ['Play guide.html', 'README.md', 'NOTICES.md']:
        shutil.copyfile(ROOT/filename,root/filename)
    for name in FILES+pics+[k+'.py' for k in SCRIPTS]:
        if (DATA/name).is_symlink():
            raise ValueError('Refusing a linked source file.')
        shutil.copyfile(DATA/name,kit/name)
    py=runtime(python_archive,kit/'Runtime')
    checked([cxx,'-std=c++17','-O3','-ffp-contract=off','-static','-s','Bake.cpp','-o',kit/'Bake.exe'],cwd=DATA)
    compile_exe(csc,MANAGED,root/LAUNCHER,DATA/'Backrooms.ico')
    def create(mode,n,path,quiet=False):
        checked([py,'-B','-u',GENERATOR,mode,n,path],cwd=kit,stdout=subprocess.DEVNULL if quiet else None)
    create('map',417017,kit/MAP)
    expected=re.search(r'ReferenceHash="([0-9a-f]{64})"',(DATA/'Session.cs').read_text(encoding='utf8'))[1]
    if digest(kit/MAP)!=expected:
        raise ValueError('Map checksum does not match Session.cs. Check the build notes and compiler.')
    plans=kit/'Plans'/'v14'
    plans.mkdir(parents=True)
    for n in seeds:
        plan=(root if n==417017 else plans)/f'Floor plan - {n:06}.html'
        create('plan',n,plan,True)
        print('Checked plan',plan.name,flush=True)
    # Do not include any runtime caches, local maps, logs or test binaries.
    allow={root/item for item in ('Play guide.html','README.md','NOTICES.md',LAUNCHER,'Floor plan - 417017.html')}
    allow.update(kit/item for item in FILES+pics+[k+'.py' for k in SCRIPTS]+['Bake.exe',MAP])
    allow.update(kit/'Runtime'/item for item in DLLS+[EMBED,'python314._pth'])
    allow.update(plans/f'Floor plan - {n:06}.html' for n in seeds if n!=417017)
    current={p for p in root.rglob('*') if p.is_file()}
    if current!=allow:
        raise RuntimeError('Unexpected release manifest '+str(current^allow))
    files=sorted(allow,key=lambda p:p.relative_to(root).as_posix())
    sums=root/'SHA256SUMS.txt'
    sums.write_text(''.join(f'{digest(p)}  {p.relative_to(root).as_posix()}\n' for p in files),
                    encoding='utf-8',newline='\n')
    archive=out/(NAME+'.zip')
    with ZipFile(archive,'x') as z:
        for path in files+[sums]:
            put(z,path.relative_to(out).as_posix(),path.read_bytes(),path.suffix.lower() not in ('.zip','.dat','.png'))
    with ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError('Corrupt release archive.')
    checksum=digest(archive)
    (out/'SHA256SUMS.txt').write_text(checksum+'  '+archive.name+'\n',encoding='ascii',newline='\n')
    print(checksum,archive.name)
    return archive

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path,help=RUNTIME_URL)
    parser.add_argument('--out',type=Path,default=ROOT/'dist')
    parser.add_argument('--cxx',default='clang++')
    parser.add_argument('--csc',default=Path(os.environ.get('WINDIR',''))/'Microsoft.NET'/'Framework64'/'v4.0.30319'/'csc.exe')
    options=parser.parse_args()
    build(options.out.resolve(),options.archive.resolve(),options.cxx,options.csc)
