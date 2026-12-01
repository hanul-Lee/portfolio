"""Apply the user's numbered logo corrections to the local portfolio assets.

Originals are cached under ignored .local/logo-revisions/20261201/.
Only sizing/cropping and WebP encoding are performed; screen pixels are not repainted.
"""
import hashlib
import json
import shutil
import unicodedata
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.local/logo-revisions/20261201'
BACKUP = ROOT / 'output/logo-update-20261201-r2/before'
REV = 'logo20261201'

# Number, asset stem, private/public, old manifest key or URL, optional source crop.
JOBS = [
 ('01','tbm-web-project','private',None,None),
 ('02','tbm-web-journal','private',None,None),
 ('03','tbm-web-project-more','private',None,None),
 ('04','tbm-web-main','private',None,None),
 ('06','tbm-sign','private',None,None),
 ('07','tbm-record','private',None,(0,0,750,1624)),
 ('07','tbm-record-2','private',None,(0,1624,750,3248)),
 ('07','tbm-record-full','private',None,None),
 ('08','tbm-hazard','private',None,None),
 ('10','tbm-home','private',None,(0,0,750,1624)),
 ('10','tbm-home-full','private',None,None),
 ('11','tbm-home-unselected','private',None,None),
 ('12','tbm-login','private',None,None),
 ('13','psc-mobile','private',None,None),
 ('14','psc-sensors-base','private',None,None),
 ('15','psc-sensors','private',None,None),
 ('16','psc-intro','private',None,None),
 ('17','psc-pc','private',None,None),
 ('18','psc-field-light','private',None,None),
 ('19','psc-field','private',None,None),
 ('20','psc-design-light','private',None,None),
 ('21','psc-design','private',None,None),
 ('22','psc-codes','private',None,None),
 ('23','psc-codes-light','private',None,None),
 ('24','platform-cover','public',None,None),
 ('25','platform-role-guest','public','assets/cases/public/platform-role-guest.png',None),
 ('26','platform-role-office','public','assets/cases/public/platform-role-office.png',None),
 ('27','platform-device','public','assets/cases/public/platform-device.png',None),
 ('28','platform-menu-options','public','assets/cases/1017/platform-menu-options.png',None),
 ('29','platform-9','public','assets/cases/platform-9.png',None),
 ('29','platform-menu','public','assets/cases/1017/platform-menu.png',(2864,1680,4744,2140)),
 ('30','platform-stockyard','public',None,None),
 ('31','platform-video','public','assets/cases/1017/platform-video.png',None),
 ('32','intra-room','private',None,None),
 ('33','intra-approval','private',None,None),
 ('34','intra-forms','private',None,None),
 ('35','intra-leave','private',None,None),
 ('36','intra-home','private',None,None),
 ('37','erp-summary','private',None,None),
 ('38','erp-share','private',None,None),
 ('39','erp-people','private',None,None),
 ('40','erp-main','private',None,None),
 ('41','ds-search','private',None,None),
 ('42','ds-shadow','private',None,None),
 ('43','ds-sidemenu','private',None,None),
 ('44','ds-colors','private',None,None),
 ('45','ds-foundation','private',None,None),
 ('46','ds-main','private',None,None),
 ('47','kanban-move-drag','public','assets/cases/data-samples/kanban-move-drag.svg',None),
 ('48','kanban-move-before','public','assets/cases/data-samples/kanban-move-before.svg',None),
 ('48','kanban-board','public','assets/cases/data-samples/kanban-board.svg',None),
 ('49','kanban-move-after','public','assets/cases/data-samples/kanban-move-after.svg',None),
 ('50','kanban-create','public','assets/cases/original-public/kanban-create.webp',None),
 ('52','ds-tokens-json','public','assets/cases/public-concepts/ds-tokens-json.svg',None),
 ('53','ds-menus','public','assets/cases/public-concepts/ds-menus.svg',None),
 ('54','ds-guide-md','public','assets/cases/public-concepts/ds-guide-md.svg',None),
 ('55','ds-ai-fixes','public','assets/cases/public-concepts/ds-ai-fixes.svg',None),
 ('Group 117128573103.png','pet-before','public','assets/cases/before-pet.png',None),
 ('Group 117127925404.png','pet-after','public','assets/cases/after-pet.png',None),
 ('mockup01.png','pet-device','public',None,None),
 ('pet06.jpg','pet-visual-system','public','assets/cases/pet-6.jpg',None),
 ('홈 · 오늘의 소임(있음).jpg','pet-home-filled','public',None,None),
 ('홈 · 오늘의 소임 없음.jpg','pet-home-empty','public',None,None),
 ('새로운 소임 추가 모달.jpg','pet-plan-add','public',None,None),
 ('실록 · 주간.jpg','pet-weekly','public',None,None),
 ('image 463402.png','pet-calendar','public',None,None),
]

def read_json(file):
 return json.loads(file.read_text())

def write_json(file,data):
 file.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def apply():
 CACHE.mkdir(parents=True,exist_ok=True)
 previous_records={r['asset']:r for r in read_json(CACHE/'applied.json')['images']} if (CACHE/'applied.json').exists() else {}
 source = next((p for p in (Path.home()/'Downloads').iterdir()
                if p.is_dir() and unicodedata.normalize('NFC',p.name)=='로고수정'),None)
 if source:
  for p in sorted(source.iterdir()):
   if p.is_file() and p.suffix.lower() in ('.png','.jpg','.jpeg','.webp'):
    shutil.copy2(p,CACHE/unicodedata.normalize('NFC',p.name))
 if not (CACHE/'01.png').exists(): raise FileNotFoundError('Missing numbered logo correction files')

 files=['src/content/projects.json','src/content/image-manifest.json','private/content.json',
        'private/image-manifest.json','src/templates/index.html','private/index.html']
 for rel in files:
  to=BACKUP/rel
  if not to.exists():
   to.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/rel,to)
 manifests={kind:read_json(ROOT/rel) for kind,rel in
            [('private','private/image-manifest.json'),('public','src/content/image-manifest.json')]}
 replacements={};primary={};records=[]
 for number,stem,kind,old,crop in JOBS:
  source_file=CACHE/(number+'.png' if number.isdecimal() else number)
  source_hash=hashlib.sha256(source_file.read_bytes()).hexdigest()
  manifest=manifests[kind]
  canonical=f'assets/cases/private/{stem}.png' if kind=='private' else (
    old if old and old.endswith('.png') else f'assets/cases/logo-updated/{stem}.png')
  previous=manifest.get(canonical) or manifest.get(old,{})
  base=canonical[:-4]+'-'+REV
  asset_root=ROOT/('private' if kind=='private' else 'src')
  # Store corrected originals for public image maintenance and reproducible crops.
  original=ROOT/'.local/image-sources'/canonical
  prior=previous_records.get(stem,{})
  reusable=prior.get('sha256')==source_hash and prior.get('crop')==(list(crop) if crop else None) and original.exists() and all((asset_root/v['src']).exists() for v in prior.get('variants',[]))
  if reusable:
   variants=prior['variants']
  else:
   image=Image.open(source_file).convert('RGBA')
   if crop:image=image.crop(crop)
   original.parent.mkdir(parents=True,exist_ok=True);image.save(original,'PNG')
   variants=[]
   widths=sorted({min(w,image.width) for w in ((480,960,1920) if kind=='private' else (480,960,1920,2560))})
   for width in widths:
    height=round(image.height*width/image.width)
    rel=f'{base}-{width}w.webp';dest=asset_root/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    image.resize((width,height),Image.Resampling.LANCZOS).save(dest,'WEBP',quality=90,method=4)
    variants.append({'src':rel,'width':width,'height':height})
  entry={**variants[-1],'variants':variants};manifest[canonical]=entry;primary[stem]=entry['src']
  for alias in {canonical,old,previous.get('src'),*[v['src'] for v in previous.get('variants',[])]}:
   if alias:replacements[alias]=entry['src']
  records.append({'number':number,'asset':stem,'kind':kind,'source':source_file.name,
                  'sha256':source_hash,
                  'crop':crop,'canonical':canonical,**entry})

 # Replace references in place while preserving all existing copy and user changes.
 old_pet=manifests['public'].get('assets/cases/pet-screens.png',{})
 for alias in {'assets/cases/pet-screens.png',old_pet.get('src'),*[v['src'] for v in old_pet.get('variants',[])]}:
  if alias:replacements[alias]=primary['pet-device']
 for rel in ['src/content/projects.json','private/content.json','src/templates/index.html','private/index.html']:
  f=ROOT/rel;text=f.read_text()
  for before,after in sorted(replacements.items(),key=lambda x:-len(x[0])):text=text.replace(before,after)
  f.write_text(text)
 for kind,rel in [('private','private/image-manifest.json'),('public','src/content/image-manifest.json')]:
  write_json(ROOT/rel,manifests[kind])

 public=read_json(ROOT/'src/content/projects.json');private=read_json(ROOT/'private/content.json')
 pet=public['caseStudies']['pet']
 pet['heroVisual']=[primary['pet-device'],'댕냥실록 · 오늘의 소임','오늘의 진행률·즉시 기록·일정을 모은 모바일 홈','portrait']
 pet['finalVisual']=[primary['pet-device'],'오늘의 돌봄 최종 화면','진행률·빠른 기록·오늘의 일정을 배치한 모바일 홈입니다.','portrait']
 pet['visuals']=[v for v in pet['visuals'] if not any(stem in v[0] for stem in ['pet-home-filled','pet-home-empty','pet-plan-add','pet-weekly','pet-calendar'])]
 for stem,title,desc in [
  ('pet-home-filled','오늘의 소임 · 일정 있음','진행률과 즉시 기록, 오늘 일정을 한 화면에서 확인'),
  ('pet-home-empty','오늘의 소임 · 빈 상태','일정이 없는 날의 안내와 소임 추가 진입'),
  ('pet-plan-add','새로운 소임 추가','항목·예정 시간·메모를 한 패널에서 입력'),
  ('pet-weekly','실록 · 주간','날짜별 돌봄 기록과 일정을 확인하는 긴 화면'),
  ('pet-calendar','실록 · 달력','달력과 날짜별 기록을 함께 확인')]:
  pet['visuals'].append([primary[stem],title,desc,'portrait'])
 pc=public['caseStudies']['platform'];kc=public['caseStudies']['kanvan'];c=private['caseStudies']
 # Use the corrected composed cover in home thumbnails; keep the full UI in the case.
 for rel in ['src/templates/index.html','private/index.html']:
  f=ROOT/rel;t=f.read_text().replace(primary['platform-9'],primary['platform-cover']);f.write_text(t)
 pc['heroVisual']=[primary['platform-cover'],'지도 기반 통합 관리 플랫폼 대표 화면','메뉴·자료 패널과 지도 화면의 구성','landscape']
 pc['annotated']['groups'][0]['shots'][1].pop('crop',None)
 pc['visuals']=[v for v in pc['visuals'] if v[0]!=primary['platform-stockyard']]
 pc['visuals'].append([primary['platform-stockyard'],'지도 위 부재·야적장 정보','지도와 자료 패널·목록을 함께 확인하는 화면','landscape'])
 kc['finalVisual'][1]='개인 칸반 보드 · 수정 원본'
 kc['finalVisual'][2]='어두운 보드와 분야별 컬럼 · 작업 카드와 상태'
 kc['stateCompare']['items'][1][2]='컬럼 사이에서 이동하는 카드를 주황 테두리로 표시한 상태입니다.'

 def extra(items,stem,title,text,layout='landscape'):
  if not any(i[0]==primary[stem] for i in items):items.append([primary[stem],title,text,layout])
 extra(c['tbm']['visuals'],'tbm-home-unselected','현장 선택 전 홈','현장을 선택하기 전의 모바일 메뉴와 안내','portrait')
 extra(c['tbm']['visuals'],'tbm-home-full','모바일 홈 전체','현장·본사 메뉴와 하단 정보를 이어서 확인','portrait')
 extra(c['tbm']['visuals'],'tbm-record-full','일지 전체 입력','작업 내용·위험요인·확인·서명을 이어서 작성하는 전체 화면','portrait')
 extra(c['tbm']['stateCompare']['items'],'tbm-web-project-more','현장 상세 · 추가 화면','선택한 현장의 안내와 정보를 확인')
 for item in c['tbm']['stateCompare']['items']:
  if len(item)>3 and item[3]=='landscape': del item[3:]
 c['tbm']['stateCompare']['intro']='관리자가 PC에서 거치는 현장 선택·상세 조회·날짜별 일지 화면입니다.'
 for stem,title,desc in [
  ('psc-sensors-base','센서 위치 · 기본 화면','거더 위 6개 측정 지점'),
  ('psc-field-light','현장 입력 · 라이트 테마','입력 표와 평면·종단·단면 결과'),
  ('psc-design-light','설계 입력 · 라이트 테마','긴장재 단계별 응력과 판정'),
  ('psc-codes-light','프로젝트 코드 선택 · 라이트 테마','현장 사진 카드와 입력 진입')]:
  extra(c['measure']['visuals'],stem,title,desc)
 c['designsystem']['visuals']=[v for v in c['designsystem']['visuals']
   if 'ds-colors.svg' not in v[0] and v[0]!=primary['ds-colors']]
 extra(c['designsystem']['visuals'],'ds-colors','Color · 실제 가이드','역할별 컬러 팔레트와 사용 기준')
 # The supplied exports contain mixed sample and original document labels.
 # Describe the source accurately instead of claiming every value was anonymized.
 for slug in ['tbm','dashboard','designsystem','measure','intranet']:
  c[slug]['publicNotice']['title']='로고 수정본 · 실제 작업 화면'
  c[slug]['publicNotice']['text']='제공된 로고 수정본을 적용한 작업 화면입니다.'
 private_home=ROOT/'private/index.html'
 home=private_home.read_text().replace('업무 프로젝트는 실제 화면에 가상 브랜드·가상 데이터를 넣었습니다.',
                                     '업무 프로젝트는 로고 수정본을 적용한 실제 작업 화면입니다.')
 private_home.write_text(home)
 write_json(ROOT/'src/content/projects.json',public);write_json(ROOT/'private/content.json',private)
 brand=ROOT/'private/brand/tbm-corrected.png';shutil.copy2(CACHE/'05.png',brand)
 write_json(CACHE/'applied.json',{'revision':REV,'images':records,
   'supportLogo':'05.png','duplicate':{'51.png':'48.png'}})
 print(f'Applied {len(records)} image outputs from {len({r[0] for r in JOBS})} corrected originals; cached logo 05 and deduplicated 51.')

if __name__=='__main__':apply()
