"""Check a local release. --smoke runs only a trusted, locally built package."""
import argparse
import os
from pathlib import Path
import sys
import re
from tempfile import TemporaryDirectory
from urllib.parse import unquote
from zipfile import ZipFile

import build


def validate(folder):
    manifest=folder/'SHA256SUMS.txt'
    expected={}
    for line in manifest.read_text(encoding='utf8').splitlines():
        sha,filename=line.split('  ',1)
        if filename in expected or not re.fullmatch('[a-f0-9]{64}',sha):
            raise ValueError('Invalid checksum manifest')
        expected[filename]=sha
    actual={p.relative_to(folder).as_posix():build.digest(p) for p in folder.rglob('*') if p.is_file() and p!=manifest}
    if actual!=expected:
        raise ValueError('File inventory or hash mismatch')
    data=folder/'Backrooms data'
    known=re.search(r'ReferenceHash="([0-9a-f]{64})"',(build.DATA/'Session.cs').read_text(encoding='utf8'))[1]
    if build.digest(data/build.MAP)!=known:
        raise ValueError('Unexpected featured map')
    pages=list(folder.rglob('*.html'))
    if len(pages)!=29:
        raise ValueError('Missing guide or plans')
    for page in pages:
        html=page.read_text(encoding='utf8')
        for link in re.findall(r'(?:href|src)="([^"]+)"',html):
            if link.startswith(('https://','#')):continue
            path=(page.parent/unquote(link.split('#')[0])).resolve()
            if not path.is_relative_to(folder.resolve()) or not path.is_file():
                raise ValueError(f'Invalid link {link} in {page.name}')
        if page.name.startswith('Floor plan'):
            if html.count('class="highout"')+html.count('class="out highout"')!=3 or html.count('class="landmarks"')!=3:
                raise ValueError('Incomplete dual-floor plan '+page.name)
    for item in build.FILES+[k+'.py' for k in build.SCRIPTS]:
        if build.digest(data/item)!=build.digest(build.DATA/item):
            raise ValueError('Mismatched source '+item)
    print(f'PASS {len(actual)} checksums and {len(pages)} local pages',flush=True)


def smoke(folder,base):
    csc=Path(os.environ['WINDIR'])/'Microsoft.NET'/'Framework64'/'v4.0.30319'/'csc.exe'
    # The harness resolves its resources relative to its own file, then
    # redirects every game path to a synthetic install in an empty folder.
    test=folder/'LifecycleTest.exe'
    build.compile_exe(csc,[build.ROOT/'tests'/'Validate.cs','Session.cs'],test)
    fake=base/'template.ini'
    fake.write_bytes(b'[URL]\r\nLocalMap=TdMainMenu\r\n[FullScreenMovie]\r\nStartupMovies=StartupMovie\r\n[SystemSettings]\r\nResX=1920\r\n')
    build.checked([test,base/'Game test',fake,'246'],cwd=folder)
    data=folder/'Backrooms data'
    py=data/'Runtime'/'python.exe'
    one=base/'demo.html'
    build.checked([py,'-B',build.GENERATOR,'plan','45',one],cwd=data)
    public=data/'Plans'/'v14'/'Floor plan - 000045.html'
    if build.digest(one)!=build.digest(public):
        raise ValueError('Plan generation differs from the packaged file')
    print('PASS clean install, launch settings, recovery and custom seed generation')


def verify(archive,run=False):
    sha=build.digest(archive)
    expected=(archive.parent/'SHA256SUMS.txt').read_text(encoding='ascii').strip()
    if expected!=sha+'  '+archive.name:
        raise ValueError('Unexpected ZIP hash')
    # Deep per-app Windows TEMP paths exceed the legacy .NET path limit
    # once the isolated game's map directory and atomic staging name are added.
    with TemporaryDirectory(prefix='qa-',dir=archive.parent) as temp:
        base=Path(temp)
        with ZipFile(archive) as z:
            paths=set()
            for info in z.infolist():
                name=info.filename
                if not name.startswith(build.FOLDER+'/') or '\\' in name or ':' in name or '..' in name.split('/') or name.casefold() in paths:
                    raise ValueError('Invalid archive name')
                paths.add(name.casefold())
            z.extractall(base)
        folder=base/build.FOLDER
        validate(folder)
        if run:smoke(folder,base)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zip',type=Path)
    parser.add_argument('--smoke',action='store_true',help='Run the packaged compiler and generator against a synthetic game folder.')
    args=parser.parse_args()
    verify(args.zip.resolve(),args.smoke)
