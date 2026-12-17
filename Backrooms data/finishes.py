"""Precompute mip levels once so the runtime needs no graphics libraries."""
from pathlib import Path
import io,zipfile,struct
from PIL import Image
root=Path(__file__).resolve().parent
def write():
    with zipfile.ZipFile(root/'stock.zip') as stock,zipfile.ZipFile(root/'Finishes.dat','w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as result:
        for file in stock.namelist():
            im=Image.open(io.BytesIO(stock.read(file))).convert('RGBA')
            data=bytearray(struct.pack('<ii',*im.size))
            while True:
                data.extend(im.tobytes('raw','BGRA'))
                if im.size==(1,1):break
                im=im.resize((max(1,im.width>>1),max(1,im.height>>1)),Image.Resampling.BOX)
            result.writestr(Path(file).stem,data)
    print('Prepared',(root/'Finishes.dat').stat().st_size,'bytes of finishes.')
if __name__=='__main__':write()
