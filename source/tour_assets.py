from pathlib import Path
from rooms import rooms
from base64 import b64encode
import subprocess
root=Path(__file__).resolve().parents[1]
out=root/'media/tour'
for key,*_ in rooms:
 src=out/(key+'.jpg') if len(key)!=2 else root/f'media/{key}.jpg'
 if not src.exists():continue
 low=out/(key+'.webp')
 if not low.exists() or low.stat().st_mtime<src.stat().st_mtime:
  subprocess.run(['ffmpeg','-loglevel','error','-y','-threads','2','-i',str(src),'-vf','scale=1536:768:flags=lanczos','-quality','82',str(low)],check=True)
 # Offline file:// needs a script-wrapped fallback to upload a local texture into WebGL.
 if len(key)>2:
  dest=out/(key+'.js')
  if not dest.exists() or dest.stat().st_mtime<src.stat().st_mtime:
   dest.write_text('window.tourBlobs["'+key+'"]="data:image/jpeg;base64,'+b64encode(src.read_bytes()).decode()+'";',encoding='ascii')

