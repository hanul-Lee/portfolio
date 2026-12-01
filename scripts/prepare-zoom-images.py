"""Keep responsive thumbnails small and provide original pixels only when zoomed."""
import hashlib
import json
import re
import shutil
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
corpus='\n'.join((ROOT/f).read_text() for f in [
 'src/content/projects.json','private/content.json','src/templates/index.html','private/index.html'])
references=set(re.findall(r'assets/[\w/.-]+\.[a-z0-9]+',corpus))
records=[]
for kind,manifest_path in [('public','src/content/image-manifest.json'),('private','private/image-manifest.json')]:
 manifest=json.loads((ROOT/manifest_path).read_text())
 asset_root=ROOT/('private' if kind=='private' else 'src')
 for key,entry in manifest.items():
  aliases={key,entry['src'],*[v['src'] for v in entry['variants']]}
  if not aliases.intersection(references):continue
  if entry['src'].endswith('.svg'):continue
  source=ROOT/'.local/image-sources'/key
  if not source.exists():source=asset_root/key
  if not source.exists():
   records.append({'key':key,'display':entry['src'],'originalAvailable':False,
                   'zoomWidth':entry['width'],'zoomHeight':entry['height']})
   continue
  with Image.open(source) as image:
   width,height=image.size;fmt=image.format
  if fmt not in ['PNG','JPEG','WEBP']:continue
  digest=hashlib.sha256(source.read_bytes()).hexdigest()[:12]
  folder='assets/cases/private/zoom-original' if kind=='private' else 'assets/cases/zoom-original'
  extension={'PNG':'.png','JPEG':'.jpg','WEBP':'.webp'}[fmt]
  url=f'{folder}/{Path(key).stem}-{digest}{extension}'
  target=asset_root/url;target.parent.mkdir(parents=True,exist_ok=True)
  if not target.exists():shutil.copy2(source,target)
  entry.update(zoom=url,zoomWidth=width,zoomHeight=height)
  records.append({'key':key,'display':entry['src'],'displayWidth':entry['width'],
                  'zoom':url,'zoomWidth':width,'zoomHeight':height,
                  'originalAvailable':True,'originalPixelsPreserved':True})
 (ROOT/manifest_path).write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
out=ROOT/'output/logo-update-20261201-r2';out.mkdir(parents=True,exist_ok=True)
(out/'zoom-sources.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(f'Prepared {sum(r["originalAvailable"] for r in records)} original-resolution zoom images; {sum(r.get("zoomWidth",0)>r.get("displayWidth",10**9) for r in records)} larger than responsive maximum')
