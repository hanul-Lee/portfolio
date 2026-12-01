"""Rebuild portfolio UI samples from the original layout/style with invented data only.

The reference PNGs stay in local/프젝. No company reference pixels, real names, signatures,
site plans, business records or document contents are embedded in these SVGs.
This prepares local review assets; it is not a record of company publication approval.
Run: .venv-fonts/bin/python scripts/build-data-samples.py
"""
from pathlib import Path
from html import escape
from io import BytesIO
import base64, math
from fontTools.ttLib import TTFont
from fontTools import subset
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'src/assets/cases/data-samples'
OUT.mkdir(parents=True,exist_ok=True)
INK='#24272d';MUTED='#69707c';LINE='#e1e4eb';BLUE='#5262ff';GREEN='#205b57'
def rect(x,y,w,h,fill='white',r=4,stroke=None):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"'+(f' stroke="{stroke}"' if stroke else '')+'/>'
def t(x,y,s,size=16,fill=INK,weight=400,anchor=None):
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}"'+(f' text-anchor="{anchor}"' if anchor else '')+'>'+escape(str(s))+'</text>'
def line(x,y,x2,y2,c=LINE,w=1,dash=None):
 return f'<path d="M{x} {y}L{x2} {y2}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>'
def circle(x,y,r,c,stroke=None):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"'+(f' stroke="{stroke}"' if stroke else '')+'/>'
def icon(x,y,name,c=MUTED,size=22):
 paths={'home':'M3 10L12 3L21 10V21H15V14H9V21H3Z','file':'M5 3H14L20 9V21H5ZM14 3V9H20M9 13H16M9 17H16','bell':'M5 17V10C5 1 19 1 19 10V17ZM9 21H15','user':'M16 7A4 4 0 1 1 8 7A4 4 0 1 1 16 7M4 22C4 12 20 12 20 22','check':'M4 12L10 18L21 5','back':'M15 4L7 12L15 20','down':'M5 9L12 16L19 9','room':'M4 21V3H20V21M9 21V14H15V21M8 7H10M14 7H16','calendar':'M3 5H21V21H3ZM7 2V8M17 2V8M3 11H21','search':'M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10M15 15L21 21','grid':'M3 3H10V10H3ZM14 3H21V10H14ZM3 14H10V21H3ZM14 14H21V21H14Z','plus':'M12 4V20M4 12H20','pen':'M4 20L5 14L16 3L21 8L10 19ZM14 5L19 10'}
 return f'<path d="{paths[name]}" transform="translate({x} {y}) scale({size/24})" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
def button(x,y,w,label,c=BLUE,h=44):return rect(x,y,w,h,c,5)+t(x+w/2,y+h/2+6,label,16,'white',600,'middle')
def pill(x,y,label,c=BLUE,bg='#edf0ff',w=70):return rect(x,y,w,26,bg,4)+t(x+w/2,y+18,label,12,c,600,'middle')
def field(x,y,w,label,value):
 return t(x,y,label,14,MUTED,500)+rect(x,y+12,w,44,'white',4,'#d9dde5')+t(x+12,y+40,value,15,INK)+icon(x+w-26,y+25,'down',MUTED,16)
def status():return t(22,28,'9:41',14,INK,600)+t(305,28,'LTE  ▰',12,INK,600)
def safe_note(x,y,light=False):return t(x,y,'화면 구성·색상 참고 / 이름·수치·문서는 가상 예시',11,'#98a5b6' if light else '#7d8591')
font=TTFont(ROOT/'src/fonts/original/SUIT-Variable.woff2')
opt=subset.Options();opt.layout_features=['*'];opt.name_IDs=['*']
ss=subset.Subsetter(options=opt);ss.populate(text=Path(__file__).read_text());ss.subset(font)
for name in font['name'].names:
 if name.nameID in [1,3,4,6,16,17]:
  values={1:'Portfolio Sample UI',3:'PortfolioSampleUI-20261130',4:'Portfolio Sample UI Variable',6:'PortfolioSampleUI-Variable',16:'Portfolio Sample UI',17:'Regular'}
  name.string=values[name.nameID].encode(name.getEncoding(),errors='replace')
font.flavor='woff2';buffer=BytesIO();font.save(buffer)
FONT=f"<style>@font-face{{font-family:SampleUI;src:url(data:font/woff2;base64,{base64.b64encode(buffer.getvalue()).decode()}) format('woff2');font-weight:100 900}}text{{font-family:SampleUI,sans-serif}}</style>"
def save(name,w,h,a,label):
 (OUT/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}"><title>{escape(label)} · UI 구성 참고 · 모든 데이터는 가상</title>{FONT}{a}</svg>')
# TBM mobile: the source's purple header, white fields, paired sign-off states and fixed action.
def mobile_base(title='TBM',active='TBM'):
 a=rect(0,0,390,844,'white',0)+status()+icon(20,57,'back',INK,20)+t(195,76,title,19,INK,700,'middle')
 a+=rect(0,770,390,74,'white',0)+line(0,770,390,770)
 for x,lab,ic in [(46,'홈','home'),(145,'TBM','file'),(244,'공지사항','bell'),(343,'더보기','grid')]:
  c=BLUE if lab==active else '#a0a2a7';a+=icon(x-10,783,ic,c,21)+t(x,824,lab,11,c,600,'middle')
 return a
# Trophy/helmet is an original vector symbol, without company artwork or photographs.
def helmet(x,y,scale=1):
 return f'<g transform="translate({x} {y}) scale({scale})">'+rect(0,60,94,12,'#ffc43d',6)+f'<path d="M9 60C9 1 85 1 85 60" fill="#f2b52a"/>'+rect(41,5,12,57,'#ffda65',5)+line(23,52,28,24,'#ffd46b',4)+line(69,52,64,24,'#ffd46b',4)+'</g>'
a=mobile_base('현장 안전 기록','홈')
a+=rect(0,98,390,227,'#485ed5',0)+t(24,128,'작업 전 확인을 함께',15,'#dce3ff',500)+t(24,165,'오늘도 안전하게',28,'white',700)+t(24,199,'기록하고 확인해요',28,'white',700)+helmet(270,130,.9)+pill(24,249,'예시 현장 A','#495ac2','white',108)
a+=rect(16,304,358,405,'white',18,'#e2e4ed')+t(34,344,'오늘의 TBM',21,INK,700)+t(34,376,'2027.04.18 · 오전 작업',14,MUTED)
for i,(lab,sub,ic) in enumerate([('담당자 확인','확인 완료','user'),('현장 책임자','확인 대기','user'),('오늘의 안전 기록','6명 참여 예정','file')]):
 yy=410+i*72;a+=rect(34,yy,34,34,'#eceeff',7)+icon(41,yy+7,ic,BLUE,20)+t(82,yy+15,lab,15,INK,600)+t(82,yy+38,sub,13,MUTED)+icon(333,yy+9,'down',BLUE,16)
a+=button(34,645,322,'TBM 작성하기')+safe_note(22,746)
save('tbm-home',390,844,a,'TBM 모바일 홈 · 원본의 보라색 헤더와 업무 목록 구성')
a=mobile_base('TBM')+field(22,125,346,'작성일','2027.04.18')+field(22,209,346,'금일 출역 인원','6명')+t(22,315,'결재자',17,INK,600)
for i,(lab,name,done) in enumerate([('담당','사용자 01',True),('현장 책임자','사용자 02',False)]):
 x=22+i*178;a+=rect(x,335,168,126,'#fafafa',6,LINE)+t(x+84,360,lab,13,MUTED,500,'middle')+t(x+84,389,name,16,INK,600,'middle')+button(x+10,408,148,'확인 완료' if done else '확인','#77521f' if done else '#ff982b',35)
a+=line(0,484,390,484,'#f1f1f1',7)+t(22,518,'주관자',15,MUTED)+t(368,518,'사용자 01',15,INK,500,'end')+t(22,563,'근로자 확인사항',18,INK,600)
for yy,lab in [(600,'개인보호구 착용상태'),(660,'건강상태')]:
 a+=t(22,yy,lab,14,MUTED)+button(22,yy+8,168,'적합',BLUE,32)+rect(200,yy+8,168,32,'white',4,'#ddd')+t(284,yy+30,'부적합',14,INK,400,'middle')
a+=rect(0,714,390,56,'white',0)+button(22,720,346,'작성하기',BLUE,42)
save('tbm-record',390,844,a,'TBM 작성 · 날짜·출역 인원·결재자·근로자 확인')
a=mobile_base('마이페이지','더보기')+rect(22,112,346,88,'#eef0ff',6)+t(42,147,'사용자 01',21,INK,600)+t(42,177,'예시 현장 A · 작성 담당',14,MUTED)
a+=t(22,241,'내 정보',17,INK,600)
for yy,lab,val in [(280,'이름','사용자 01'),(329,'소속','예시 운영팀'),(378,'현장','예시 현장 A')]:a+=t(22,yy,lab,14,MUTED)+t(368,yy,val,15,INK,500,'end')+line(22,yy+17,368,yy+17)
a+=t(22,443,'서명 설정',17,INK,600)+rect(22,465,346,152,'#fafafa',4,LINE)+t(195,548,'SAMPLE',29,'#9a9da5',500,'middle')+t(195,585,'실제 서명 대신 사용하는 예시 표시',12,MUTED,400,'middle')+button(22,641,346,'저장')+safe_note(22,740)
save('tbm-profile',390,844,a,'마이페이지 서명 등록 · 실제 서명 없이 예시 표시')
saved=a+rect(0,0,390,844,'#00000077',0)+rect(24,332,342,153,'white',8)+t(44,370,'서명 변경',18,INK,700)+t(44,408,'예시 표시가 저장되었습니다.',15,INK)+rect(44,438,302,31,'#eee',4)+t(195,459,'닫기',13,INK,500,'middle')
save('tbm-saved',390,844,saved,'서명 저장 결과 · 원본의 중앙 확인 팝업 구성')
# TBM PC: compact dark toolbars, record list and a white document/viewer pane.
def desk_shell(title):
 a=rect(0,0,1600,950,'#292c35',0)+rect(0,0,1600,58,'#20232c',0)+t(22,37,'안전 기록',20,'#a7b7ff',700)+t(250,37,title,19,'white',600)
 for x,lab in [(1150,'목록'),(1238,'문서'),(1326,'저장'),(1414,'닫기')]:a+=rect(x,16,74,28,'#363b47',4)+t(x+37,35,lab,12,'#dce2ee',500,'middle')
 a+=rect(0,58,178,892,'#242832',0)
 for i,lab in enumerate(['전체 기록','현장 목록','안전 일지','관련 문서','자료 설정']):
  yy=100+i*57
  if i==2:a+=rect(10,yy-24,156,42,'#465374',4)
  a+=icon(22,yy-16,'file','#bbc4d4',18)+t(54,yy,lab,14,'#d8dfeb',500)
 return a
journal=desk_shell('TBM 일지 확인')+rect(192,74,1390,860,'white',2)+rect(205,86,1364,38,'#f2f3f7',2)+t(224,111,'예시 현장 A / 2027.04.18 / 오전 작업',17,INK,600)
for x,lab in [(219,'작성일'),(432,'출역 인원'),(645,'작성자'),(858,'확인 상태')]:journal+=t(x,158,lab,13,MUTED,600)
for x,val in [(219,'2027.04.18'),(432,'6명'),(645,'사용자 01'),(858,'검토 중')]:journal+=t(x,190,val,19,INK,600)
journal+=line(219,211,1544,211)+t(219,248,'TBM 안전 기록',27,INK,700)
for i,(lab,val) in enumerate([('작업 구분','장비 이동 전 준비'),('작업 장소','예시 구역 A'),('공유 사항','이동 동선과 대기 구역'),('위험 요인','장비 이동 시 동선 간섭'),('예방 활동','보행 통로와 장비 구역 분리')]):
 y=280+i*78;journal+=rect(219,y,250,78,'#f0f1f5',0,LINE)+t(238,y+44,lab,16,INK,500)+rect(469,y,1075,78,'white',0,LINE)+t(491,y+44,val,17,INK)
journal+=t(219,727,'참여자 확인',19,INK,600)
for i in range(6):
 x=219+i*221;journal+=rect(x,750,211,114,'#fafafa',4,LINE)+t(x+106,784,f'사용자 {i+1:02}',15,INK,600,'middle')+t(x+106,825,'확인 완료' if i<5 else '확인 대기',14,BLUE if i<5 else '#c27824',600,'middle')
journal+=safe_note(219,909)
save('tbm-journal',1600,950,journal,'TBM PC 일지 · 원본의 어두운 도구 영역과 흰 양식 구성')
def documents(state='view'):
 a=desk_shell('관련 문서 열람')+rect(188,73,482,861,'#353a46',2)+t(210,110,'예시 문서 목록',18,'#e0e6ef',600)
 names=['작업 전 안내.pdf','장비 점검 예시.pdf','안전 교육 안내.pdf','작업 기록 양식.pdf','참여 확인 예시.pdf','문서 작성 안내.pdf']
 for i,name in enumerate(names):
  yy=139+i*65
  if i==0 and state!='empty':a+=rect(199,yy,460,57,'#4d5874',3)
  a+=icon(212,yy+17,'file','#b8c3d9',21)+t(246,yy+26,name,16,'#e4e8f1',500)+t(246,yy+46,'예시 운영팀 · 2027.04.18',11,'#aab3c2')
 a+=rect(684,73,897,861,'#424755',2)+rect(699,86,866,44,'#303541' if state!='edit' else '#4e587e',2)+t(719,115,'문서 선택 전' if state=='empty' else '작업 전 안내.pdf',16,'white',600)
 if state=='empty':
  a+=t(1132,487,'왼쪽 목록에서 문서를 선택해 주세요.',24,'#d6dce8',500,'middle')+t(1132,527,'선택한 문서를 이 자리에서 확인합니다.',16,'#a9b3c5',400,'middle')
 else:
  a+=t(1504,114,'취소     저장' if state=='edit' else '1 / 2     100%     다운로드',13,'#d6dce8',400,'end')+rect(738,152,788,725,'white',1)+t(780,204,'예시 운영팀 / 안전 안내',13,MUTED)+t(780,263,'작업 전 확인 안내',36,INK,600)+line(780,293,1480,293)+t(780,338,'예시 현장 A · 2027.04.18',18,MUTED)
  for i,(title,desc) in enumerate([('01  보호구 확인','작업 시작 전 안전모와 안전화 착용을 확인합니다.'),('02  이동 동선 공유','장비 이동 구역과 보행 통로를 구분해 안내합니다.'),('03  작업 구역 정리','장애물을 정리하고 확인 내용을 기록합니다.')]):
   yy=420+i*128;a+=t(780,yy,title,23,INK,600)+t(780,yy+44,desc,18,MUTED)
  if state=='edit':a+=rect(775,761,700,62,'#f6f7fc',0,'#98a7db')+t(795,798,'예시 문구를 편집하는 영역',17,MUTED)
  a+=t(780,839,'이 문서는 포트폴리오 설명을 위한 가상 문서입니다.',14,'#89919e')
 return a
for suffix,state in [('documents','view'),('state-empty','empty'),('state-view','view'),('state-edit','edit')]:save('tbm-'+suffix,1600,950,documents(state),'문서 열람 '+state+' · 가상 문서')
# ERP: source navy sidebar, compact white panels, central gauge and project/person detail.
NAVY='#202848';ERPBG='#f3f5fa';ACC='#555bff'
def erp_shell(title,active='비용·인원 분석'):
 a=rect(0,0,1800,1080,ERPBG,0)+rect(0,0,248,1080,NAVY,0)+t(24,43,'COST VIEW',24,'white',700)+t(24,67,'예시 워크스페이스',13,'#b3bad2')
 for i,lab in enumerate(['프로젝트 정보','비용·인원 분석','일정','교육','재무','자료실','설정']):
  yy=138+i*58
  if lab==active:a+=rect(10,yy-27,228,43,'#eceeff',4)
  a+=icon(24,yy-19,'grid',ACC if lab==active else '#c2c9db',18)+t(55,yy,lab,16,ACC if lab==active else '#f1f3fc',600 if lab==active else 400)
 a+=rect(0,1000,248,80,'#19213b',0)+t(24,1032,'사용자 01',16,'white',600)+t(24,1059,'예시 운영팀',13,'#b1bad0')+rect(248,0,1552,68,'white',0)+t(274,42,'워크스페이스   /   전체 현황',16,MUTED)+t(1760,42,'2027.04.30 기준    사용자 01',14,INK,400,'end')
 a+=t(276,111,title,24,INK,700)+rect(276,130,1496,61,'white',5,LINE)
 for x,w,lab,val in [(294,250,'조회 기간','2027.04.01 - 04.30'),(578,182,'조회 범위','전체'),(801,240,'프로젝트','전체 프로젝트')]:a+=t(x,153,lab,12,MUTED)+rect(x+70,140,w-64,37,'white',3,'#d8deea')+t(x+81,164,val,13,INK)
 a+=button(1654,142,96,'조회',ACC,35)
 return a
def panel(x,y,w,h,title):return rect(x,y,w,h,'white',6,LINE)+t(x+18,y+30,title,18,INK,600)+line(x,y+45,x+w,y+45)
def gauge(cx,cy,r,f,labels=('설계','검토','운영')):
 # Semicircle sits fully below the panel header; the value lives inside the arc, the legend beside it.
 sw=18;a=f'<path d="M{cx-r} {cy}A{r} {r} 0 0 1 {cx+r} {cy}" stroke="#eceef3" stroke-width="{sw}" fill="none"/>'
 colors=['#245c63','#c19b5d','#6a849a'];start=math.pi;gap=.025
 for frac,col in zip([.38,.32,.30],colors):
  end=start+math.pi*frac;s0,e0=start+gap/2,end-gap/2
  x1=cx+r*math.cos(s0);y1=cy+r*math.sin(s0);x2=cx+r*math.cos(e0);y2=cy+r*math.sin(e0)
  a+=f'<path d="M{x1:.2f} {y1:.2f}A{r} {r} 0 0 1 {x2:.2f} {y2:.2f}" stroke="{col}" stroke-width="{sw}" fill="none"/>';start=end
 a+=t(cx,cy-30,'총 투입 시간',11,MUTED,500,'middle')+t(cx,cy-4,f'{f:,}h',24,INK,700,'middle')
 for i,(lab,frac,col) in enumerate(zip(labels,[.38,.32,.30],colors)):
  yy=cy-46+i*24;a+=f'<circle cx="{cx+r+40}" cy="{yy-4}" r="5" fill="{col}"/>'+t(cx+r+54,yy,lab,13,INK,500)+t(cx+r+168,yy,f'{int(frac*100)}%',13,MUTED,600,'end')
 return a
def erp_overview(detail=False):
 a=erp_shell('프로젝트 A 상세 현황' if detail else '비용·인원 현황')
 if detail:a=a.replace('전체 프로젝트','프로젝트 A')
 a+=panel(276,209,300,151,'진행 프로젝트')+pill(294,272,'주관','#2070d5','#e9f2ff',58)+t(355,300,'1개' if detail else '3개',33,INK,700)+pill(431,272,'지원','#a36c15','#fff1da',58)+t(492,300,'0개' if detail else '2개',33,INK,700)
 a+=panel(592,209,402,151,'프로젝트별 투입 시간')+gauge(700,344,64,120 if detail else 240,('설계','검토','운영') if detail else ('프로젝트 A','프로젝트 B','프로젝트 C'))
 a+=panel(1010,209,450,151,'비용 현황')
 for x,lab,val,c in [(1031,'집행 비용','60,000,000원' if detail else '120,000,000원','#5364c8'),(1244,'예산 잔액','40,000,000원' if detail else '80,000,000원','#df9a35')]:a+=pill(x,270,lab,c,'#f3f5fa',94)+t(x,324,val,22,INK,700)
 a+=panel(1476,209,296,151,'근태 현황')+t(1495,290,'확인할 기록 1건',20,INK,600)+t(1495,325,'기준 초과 시간 확인',14,MUTED)
 a+=panel(276,378,1496,367,'프로젝트 A 직무별 진행 현황' if detail else '프로젝트별 상세 진행 현황')
 cols=[(294,'프로젝트'),(522,'투입 시간'),(822,'집행 비용'),(1123,'투입 인원'),(1384,'구분별 비용')]
 for x,lab in cols:a+=t(x,451,lab,13,MUTED,600)
 projects=[('설계','프로젝트 A / 예시 설계팀',60,30000000,6),('검토','프로젝트 A / 예시 검토팀',36,18000000,4),('운영','프로젝트 A / 예시 운영팀',24,12000000,2)] if detail else [('프로젝트 A','서비스 운영 개선',120,60000000,12),('프로젝트 B','업무 관리 도구',72,36000000,8),('프로젝트 C','자료 조회 개선',48,24000000,5)]
 for i,(name,sub,hrs,cost,ppl) in enumerate(projects):
  yy=491+i*83;a+=t(294,yy,name,18,INK,700)+t(294,yy+26,sub,13,MUTED)+pill(294,yy+38,'진행 중','#6b72aa','#f1f2fa',66)
  for x,val,col,maxv,unit in [(522,hrs,'#5b67f7',160,'h'),(822,cost,'#8297c9',80000000,'원'),(1123,ppl,'#88b8a0',16,'명')]:
   a+=t(x,yy,f'{val:,}{unit}',15,col,600)+rect(x,yy+17,235,8,'#edf0f6',2)+rect(x,yy+17,235*val/maxv,8,col,2)+t(x+235,yy+47,f'예시 합계 {val:,}{unit}',11,MUTED,400,'end')
  for j,(lab,ratio) in enumerate([('인건비',.7),('운영비',.2),('기타',.1)]):
   a+=t(1384,yy-9+j*20,lab,12,MUTED)+t(1738,yy-9+j*20,f'{int(cost*ratio):,}',12,INK,500,'end')
  if i<2:a+=line(294,yy+62,1750,yy+62)
 a+=panel(276,763,1036,245,'인원별 현황')
 for i,(name,team,h,project) in enumerate([('사용자 01','예시 설계팀',8,'프로젝트 A'),('사용자 02','예시 검토팀',9,'프로젝트 B'),('사용자 03','예시 운영팀',6,'프로젝트 C')]):
  x=294+i*334;a+=rect(x,824,316,158,'#fafbfe',4,LINE)+t(x+16,852,name,17,INK,600)+t(x+16,879,team,12,MUTED)+t(x+16,912,'프로젝트 A' if detail else project,14,INK)+t(x+16,951,f'{h} / 8h',25,'#d14860' if h>8 else ACC,700)+t(x+293,951,'기준 초과' if h>8 else '정상',12,'#d14860' if h>8 else MUTED,500,'end')
 a+=panel(1328,763,444,245,'프로젝트별 집행 비중')
 for i,(lab,val,c) in enumerate([('프로젝트 A',50,'#5264c7'),('프로젝트 B',30,'#a68b56'),('프로젝트 C',20,'#7289a3')]):
  yy=845+i*55;a+=t(1346,yy,['설계','검토','운영'][i] if detail else lab,14,INK)+rect(1452,yy-12,210,12,'#f0f2f7',2)+rect(1452,yy-12,210*val/100,12,c,2)+t(1748,yy,f'{val}%',14,INK,600,'end')
 if detail:a=a.replace('프로젝트별 집행 비중','직무별 집행 비중')
 a+=safe_note(276,1046)
 return a
save('erp-overview',1800,1080,erp_overview(),'ERP 전체 현황 · 네이비 메뉴·흰 패널·투입 시간 게이지 구성')
save('erp-detail',1800,1080,erp_overview(True),'ERP 프로젝트별 상세 · 모든 인물·프로젝트·비용·시간은 가상')
a=rect(0,0,1500,950,'#f5f6fb',0)+t(56,76,'조회 조건 → 요약 수치 → 프로젝트·인원 상세',32,INK,700)+t(56,114,'전사 · 프로젝트 · 개인, 같은 정보 순서로 읽는 조회 구조',17,MUTED)
for i,(title,desc) in enumerate([('조회 조건','기간 / 조직 / 프로젝트'),('요약 수치','총 투입 비용 / 프로젝트 / 시간'),('상세 내역','프로젝트별 진행 / 인원별 기록')]):
 x=56+i*475;a+=panel(x,166,437,643,title)+t(x+22,242,desc,17,MUTED)
 if i==0:
  for j,(lab,val) in enumerate([('조회 범위','전사'),('조회 기간','2027.04.01 - 04.30'),('프로젝트','전체 프로젝트')]):a+=field(x+22,310+j*113,393,lab,val)
  a+=button(x+22,688,393,'조회',ACC)
 elif i==1:
  for j,(lab,val) in enumerate([('총 투입 비용','120,000,000원'),('진행 프로젝트','3개'),('총 투입 시간','240h')]):a+=rect(x+22,284+j*149,393,124,'#f8f9fd',4,LINE)+t(x+42,321+j*149,lab,15,MUTED)+t(x+42,364+j*149,val,29,ACC if j==0 else INK,700)
 else:
  for j,(lab,val) in enumerate([('프로젝트 A','120h · 60,000,000원'),('프로젝트 B','72h · 36,000,000원'),('프로젝트 C','48h · 24,000,000원'),('사용자 02','9 / 8h · 기준 초과')]):a+=rect(x+22,284+j*112,393,92,'#f8f9fd',4,LINE)+t(x+40,319+j*112,lab,19,INK,600)+t(x+40,353+j*112,val,16,MUTED)
a+=safe_note(56,895);save('erp-structure',1500,950,a,'ERP 조회 조건·요약·상세 정보 구조')
a=rect(0,0,900,1000,'white',0)+t(54,77,'메뉴 선택과 비용 합계',31,INK,700)+rect(54,124,792,350,NAVY,6)+t(82,164,'조회 범위',17,'#d6dcef',500)
for i,(lab,on) in enumerate([('전사',True),('프로젝트',False),('개인',False)]):
 x=82+i*245;a+=rect(x,188,233,48,'#e9ecff' if on else NAVY,3,'#7783a5')+t(x+116,219,lab,18,ACC if on else '#d6dcef',600,'middle')
for i,lab in enumerate(['전체 현황','비용·인원 분석','프로젝트 상세']):
 yy=290+i*62;a+=rect(82,yy-25,736,48,'#e0e7ff' if i==1 else NAVY,3)+t(104,yy+6,lab,20,ACC if i==1 else 'white',600)
a+=t(54,545,'비용 구성 · 가상 예시',24,INK,700)
for i,(lab,val) in enumerate([('인건비','84,000,000원'),('운영비','24,000,000원'),('기타','12,000,000원'),('합계','120,000,000원')]):
 yy=610+i*76;a+=t(68,yy,lab,20,INK,500)+t(832,yy,val,24,ACC if i==3 else INK,700,'end')+line(54,yy+25,846,yy+25)
a+=safe_note(54,963);save('erp-scope',900,1000,a,'활성 메뉴와 비용 합계 · 원본 네이비·하이라이트 색상')
a=rect(0,0,1200,720,'white',0)+t(64,88,'인원별 투입 시간',34,INK,700)+t(64,129,'기준 시간과 초과 상태를 함께 확인',18,MUTED)
for i,(name,h,over) in enumerate([('사용자 01',8,False),('사용자 02',9,True),('사용자 03',6,False)]):
 yy=203+i*136;a+=rect(64,yy,1072,112,'#fff3f5' if over else '#f8f9fd',5,LINE)+t(88,yy+41,name,21,INK,600)+t(88,yy+77,'예시 운영팀',15,MUTED)+t(340,yy+65,f'{h} / 8h',35,INK,700)
 for j in range(10):a+=rect(550+j*42,yy+43,36,18,'#ce4a65' if j>=8 and j<h else '#5367c8' if j<h else '#e8eaf1',2)
 a+=t(1105,yy+83,'초과 1h' if over else '정상',16,'#c64161' if over else MUTED,600,'end')
a+=safe_note(64,669);save('erp-overtime',1200,720,a,'투입 시간 상태 · 원본의 수치·기준·빨간 초과 표시')
# Intranet: source dark green bar, white office modules and the prominent central home action.
def intra_shell(title,active='홈'):
 a=rect(0,0,390,844,'#f5f7f6',0)+status()+rect(0,44,390,61,GREEN,0)+icon(18,64,'back','white',20)+t(195,83,title,22,'white',600,'middle')
 a+=rect(0,775,390,69,'white',0)+line(0,775,390,775)
 for x,lab,ic in [(40,'전자결재','file'),(115,'공지사항','bell'),(274,'회의실','room'),(351,'휴가/출장','calendar')]:a+=icon(x-10,789,ic,'#9da4a3',21)+t(x,828,lab,10,MUTED,500,'middle')
 a+=circle(195,785,34,GREEN)+icon(181,768,'home','white',28)
 return a
intra_home=intra_shell('업무 홈')+rect(18,124,354,170,'white',8,LINE)+circle(56,165,20,'#dcebea')+icon(45,152,'user',GREEN,23)+t(94,164,'사용자 01',20,INK,600)+t(94,188,'예시 운영팀 · DEMO-001',12,MUTED)
for i,(lab,num) in enumerate([('결재 대기','2건'),('기안 문서','3건'),('반려 문서','1건')]):
 x=39+i*115;intra_home+=t(x,238,lab,13,MUTED)+t(x,271,num,27,GREEN,700)
intra_home+=t(20,337,'빠른 업무',21,INK,600)
for i,(lab,desc,ic) in enumerate([('회의실 예약','빈 회의실과 시간 확인','room'),('전자결재','기안·결재 문서 확인','file'),('휴가·근태 신청','남은 일수와 신청 상태','calendar')]):
 yy=358+i*79;intra_home+=rect(18,yy,354,65,'white',7,LINE)+icon(34,yy+20,ic,GREEN,25)+t(79,yy+29,lab,17,INK,600)+t(79,yy+51,desc,12,MUTED)+icon(341,yy+25,'down',GREEN,16)
intra_home+=rect(18,623,354,115,'white',7,LINE)+t(36,656,'공지사항',17,INK,600)+line(36,674,354,674)+t(36,704,'예시 안내 · 4월 업무 일정',14,MUTED)+t(36,724,'2027.04.16',11,'#8c949c')
save('intranet-home',390,844,intra_home,'모바일 인트라넷 홈 · 원본 녹색 헤더와 업무 모듈')
def room_base():
 a=intra_shell('회의실')+t(20,141,'회의실 현황',19,INK,600)+line(20,154,370,154,GREEN,2)
 # Entirely invented grid, not the source building plan.
 a+=rect(20,174,350,140,'#edf1f5',7,LINE)+rect(34,190,94,57,'#7dc1f2',3)+rect(132,190,94,57,'#7dc1f2',3)+rect(230,190,124,57,'#ffc971',3)+rect(34,252,126,45,'#b9dcd0',3)+rect(164,252,190,45,'#f6deb5',3)
 for x,y,lab in [(81,222,'회의실 A'),(179,222,'회의실 B'),(292,222,'회의실 C'),(97,281,'회의실 D'),(259,281,'공용 공간')]:a+=t(x,y,lab,12,INK,500,'middle')
 for i,(lab,stat) in enumerate([('회의실 A','사용 가능'),('회의실 B','10:00 - 11:00 예약'),('회의실 C','사용 가능')]):
  yy=338+i*117;a+=rect(20,yy,350,102,'white',8,LINE)+t(38,yy+32,lab,18,INK,600)+t(38,yy+58,stat,13,MUTED)+rect(38,yy+72,314,22,'#eff5f3',11,GREEN)+t(195,yy+88,'예약하기',12,GREEN,600,'middle')
 return a
room=room_base()
def booking(conflict=False):
 a=room+rect(0,105,390,670,'#00000050',0)+rect(20,282,350,445,'white',14)+t(40,317,'회의실 예약',20,INK,600)
 a+=field(40,351,310,'회의실 선택','회의실 A')+field(40,438,310,'일자','2027.04.18')
 a+=field(40,525,145,'시작 시간','09:00')+field(205,525,145,'종료 시간','10:30')
 a+=t(40,615,'목적 및 사유',14,MUTED)+rect(40,627,310,42,'white',4,LINE)+t(52,653,'예시 팀 회의',15,INK)
 if conflict:a+=rect(40,676,310,32,'#fff2ed',4)+t(195,697,'이미 예약된 시간입니다. 시간을 변경해 주세요.',12,'#ba4e30',500,'middle')
 else:a+=button(40,676,310,'예약하기',GREEN,34)
 return a
save('intranet-booking',390,844,booking(),'회의실 예약 · 원본의 공간 현황과 예약 입력 팝업')
save('intranet-conflict',390,844,booking(True),'예약 시간 충돌 · 가상 데이터로 구성한 보완 상태 제안')
a=intra_shell('전자결재')+rect(20,123,350,118,'white',7,LINE)+t(40,157,'사용자 01 · 예시 운영팀',16,INK,600)
for i,(lab,val) in enumerate([('남은 연차','8일'),('사용 일수','3일'),('승인 대기','1건')]):a+=t(41+i*112,193,lab,12,MUTED)+t(41+i*112,226,val,23,GREEN,700)
a+=rect(0,105,390,670,'#00000040',0)+rect(20,269,350,459,'white',14)+t(40,307,'근태 신청',20,INK,600)
for yy,lab,val in [(340,'신청 종류','연차'),(424,'신청 기간','2027.04.22 - 04.22'),(508,'결재자','사용자 02'),(592,'신청 사유','개인 일정 · 예시')]:a+=field(40,yy,310,lab,val)
a+=button(40,679,310,'신청하기',GREEN,34)
save('intranet-request',390,844,a,'근태 신청 · 원본의 흰 입력 팝업과 녹색 주요 동작')
a=rect(0,0,1520,1000,'#f1f5f4',0)+t(65,109,'전자결재와 회의실 예약을 모바일에서',41,GREEN,700)+t(65,158,'원본의 녹색 헤더 · 업무 모듈 · 중앙 홈 버튼 구성',22,MUTED)
a+=f'<g transform="translate(250 217) scale(.82)">{intra_home}</g><g transform="translate(700 217) scale(.82)">{booking()}</g>'+safe_note(65,953)
save('intranet-overview',1520,1000,a,'모바일 인트라넷 · 실제 UI 구성 참고와 가상 업무 데이터')
# Measurement: original charcoal table/graph split; generic beam, no real structure geometry.
DARK='#252935';DARKER='#191d27';DLINE='#454b5a';SKY='#82b6cd'
def beam(x,y,w,h,kind='plan'):
 a=rect(x,y,w,h,DARK,0,DLINE)+rect(x+12,y+12,204,27,'#3c4251',3)+t(x+23,y+31,'변위 측정 결과 · '+kind,12,'#dce3ef',500)
 mid=y+h*.6
 a+=line(x+40,mid,x+w-35,mid,'#d9e0e7',2)
 a+=f'<path d="M{x+40} {mid}Q{x+w/2} {mid-h*.23} {x+w-35} {mid}" fill="none" stroke="{SKY}" stroke-width="2"/>'
 a+=f'<path d="M{x+40} {mid-3}Q{x+w/2} {mid-h*.36} {x+w-35} {mid-3}" fill="none" stroke="#ea7778" stroke-dasharray="5 4"/>'
 a+=t(x+w/2,mid+36,'예시 변위 1.2mm',13,SKY,500,'middle')
 return a
measure=rect(0,0,1680,1000,DARKER,0)+rect(0,0,1680,64,DARKER,0)+t(28,42,'거더 측정 관리',26,'white',600)+t(1647,40,'예시 현장 A · 가상 측정 데이터',14,'#aab5c5',400,'end')
measure+=rect(0,64,608,936,DARKER,0)+rect(22,84,564,43,'#393f4d',5)+t(40,112,'예시 부재 A / 측정 세션 DEMO-001',16,'#e5e9f3',500)+icon(553,97,'down','#b9c5d8',17)
for i,(lab,w) in enumerate([('위치',96),('구분',96),('X',88),('Y',88),('Z',88),('차이',88)]):measure+=rect(22+sum([96,96,88,88,88,88][:i]),145,w,57,DARK,0,DLINE)+t(22+sum([96,96,88,88,88,88][:i])+w/2,179,lab,14,'white',500,'middle')
for i in range(15):
 yy=202+i*44
 for j in range(6):
  xx=22+sum([96,96,88,88,88,88][:j]);w=[96,96,88,88,88,88][j];measure+=rect(xx,yy,w,44,'#363c4b' if i%2 else '#303643',0,DLINE)
  value=['시점' if i<5 else '중앙' if i<10 else '종점',['SET','중간','최종'][i%3],f'{(i%4)*.4:.1f}',f'{(i%3)*.3:.1f}',f'{(i%5)*.2:.1f}','0.2'][j]
  measure+=t(xx+w/2,yy+28,value,13,'#d0d6e1',400,'middle')
measure+=button(110,902,170,'저장',SKY,41)+button(323,902,170,'완료','#3b4251',41)
measure+=beam(608,64,1072,292,'평면')+beam(608,356,1072,292,'종단')
for i in range(3):
 x=608+i*357;measure+=rect(x,648,357,352,DARK,0,DLINE)+rect(x+12,660,246,27,'#3b4250',3)+t(x+24,679,['단면 · 시점','단면 · 중앙','단면 · 종점'][i],12,'#e1e6ee',500)
 measure+=f'<path d="M{x+94} 745H{x+254}V770H{x+202}V916H{x+254}V942H{x+94}V916H{x+147}V770H{x+94}Z" fill="none" stroke="#d8e1eb" stroke-width="2"/>'
 measure+=line(x+179,719,x+166,964,SKY,2)+t(x+266,739,'x: 1.2mm',12,SKY)+t(x+266,768,'y: 0.6mm',12,SKY)
save('measure-desktop',1680,1000,measure,'구조물 측정 PC · 원본 차콜 테이블과 평면·종단·단면 그래프 구성')
def measure_mobile(state='collect'):
 a=rect(0,0,390,844,DARKER,0)+t(20,28,'9:41',14,'white',600)+t(325,28,'LTE',12,'white')+t(195,75,'거더관리',23,'white',600,'middle')+line(0,95,390,95,DLINE)
 if state=='start':
  a+=t(28,157,'예시 부재 A',27,'white',600)+t(28,197,'가상 현장 · DEMO-001',15,'#98a8be')
  a+=f'<path d="M96 330L238 290L298 320L158 360Z M158 360V528L212 548V378L298 348V320 M96 330V358L137 373V535L212 568V548" fill="#cad4df" stroke="#889aaf" stroke-width="2"/>'
  a+=t(28,649,'센서 연결 상태를 확인하고 측정을 시작합니다.',15,'#c9d3df')+button(28,703,334,'측정 시작',SKY,48)
 else:
  for i,(lab,val) in enumerate([('예시 부재','A-01'),('측정 세션','DEMO-001'),('연결 채널','4 / 4'),('수집 상태','연결 확인 필요' if state=='dropout' else '정상 수집 중')]):
   yy=123+i*61;a+=t(24,yy,lab,13,'#8f9eb3')+t(366,yy,val,17,'#f2b076' if state=='dropout' and i==3 else '#d7e0ee',500,'end')+line(24,yy+20,366,yy+20,DLINE)
  a+=rect(20,372,350,173,DARK,6)+t(40,405,'채널별 측정 예시',16,'#dee5ef',600)
  for i,(lab,val) in enumerate([('CH-01','+1.2mm'),('CH-02','+0.6mm'),('CH-03','+0.8mm'),('CH-04','+1.0mm')]):a+=t(40,439+i*27,lab,14,'#94a5ba')+t(347,439+i*27,val,15,SKY,500,'end')
  a+=t(24,586,'안전 판정에 사용할 수 없는 가상 수치입니다.',13,'#9eacbf')
  if state=='dropout':a+=rect(20,619,350,74,'#423a34',6)+t(38,647,'입력한 측정값은 유지됩니다.',17,'#ffd5ab',600)+t(38,675,'연결을 확인한 뒤 다시 시도해 주세요.',13,'#cfb294')
  a+=button(20,716,165,'다시 연결' if state=='dropout' else '측정 일시 정지',SKY,45)+button(195,716,175,'측정 완료','#4b5567',45)
 a+=t(195,814,'UI 구성 참고 · 모든 측정 데이터는 가상',11,'#8090a5',400,'middle')
 return a
for name,state in [('start','start'),('mobile','collect'),('dropout','dropout')]:save('measure-'+name,390,844,measure_mobile(state),'측정 모바일 '+state+' · 예시 부재와 가상 데이터')
# Design system: source green navigation and neutral specimen panels, no company brand/logo.
DS='#1c5b50'
def ds_shell(title,sub):
 a=rect(0,0,1500,950,'white',0)+t(56,48,'UI GUIDE',21,DS,700)+t(1040,47,'Brand     Foundation     Component',13,MUTED)+button(1328,23,116,'Request',DS,34)+line(40,73,1460,73)
 return a+t(64,142,title,37,INK,700)+t(64,182,sub,18,MUTED)
a=ds_shell('Design System','실무 가이드의 녹색 포인트와 문서형 레이아웃을 기준으로 구성한 예시입니다.')+rect(64,225,1372,245,'#102d30',8)+t(96,288,'Design System',45,'white',700)+t(96,336,'화면을 만드는 공통 기준',24,'#d3e5df',500)+t(96,381,'컬러 역할 · 입력 상태 · 검색 배치',19,'#a1c4b9')
for i,(title,sub,col,ic) in enumerate([('Brand','브랜드 표현의 기준',DS,'grid'),('Foundation','색상 · 간격 · 글꼴','#61666b','file'),('Component','입력 · 검색 · 버튼','#cc6125','plus')]):
 x=64+i*466;a+=rect(x,502,440,278,'#f5f6f6',5)+rect(x+18,520,404,157,col,3)+icon(x+182,558,ic,'white',54)+t(x+20,718,title,24,INK,600)+t(x+20,752,sub,16,MUTED)
a+=safe_note(64,900);save('ds-cover',1500,950,a,'공통 UI 가이드 · 원본 녹색·문서형 가이드 구성')
def ds_spec(kind):
 title,sub=('Input Field','읽기 전용 · 편집 · 포커스 상태를 같은 크기로 비교합니다.') if kind=='input' else ('Search Bar','검색 상태와 검색 배치의 기준을 정의합니다.')
 a=ds_shell(title,sub)+rect(64,223,1372,570,'#f6f6f6',5)
 for i,(lab,value,col,bg) in enumerate([('기본','검색어를 입력하세요.','#d7dce0','white'),('포커스','검색어를 입력하세요.',DS,'white'),('입력 중','가상 자료명',DS,'white'),('비활성','검색어를 입력하세요.','#e0e3e6','#eceeef'),('읽기 전용','2027.04.18','none','#eceeef'),('편집','2027.04.18','#d7dce0','white')]):
  x=96+(i%2)*675;y=272+(i//2)*155;a+=t(x,y,lab,18,INK,600)+rect(x,y+20,610,59,bg,0,col if col!='none' else None)+t(x+17,y+57,value,19,'#a0a6ad' if i==3 else MUTED)
  if kind=='search':a+=rect(x+565,y+20,45,59,DS if i!=3 else '#c8cecb',0)+icon(x+578,y+39,'search','white',20)
  a+=t(x,y+112,['회색 테두리 · 안내 문구','녹색 테두리 · 포커스 유지','본문색 입력값 · 수정 가능','흐린 배경 · 사용 불가','연한 배경 · 수정 불가','흰 배경 · 테두리로 편집 가능 표시'][i],14,MUTED)
 a+=safe_note(64,900)
 return a
save('ds-input',1500,950,ds_spec('input'),'입력 상태 가이드 · 원본의 녹색 테두리와 중립 바탕')
save('ds-search',1500,950,ds_spec('search'),'검색 상태 가이드 · 원본의 녹색 검색 버튼과 문서형 구성')
a=ds_shell('Color','강조 · 배경 · 테두리 · 본문의 역할을 나눠 사용합니다.')
for i,(col,lab) in enumerate([(DS,'Primary'),('#e7efec','Surface'),('#f5f5f5','Background'),('#d8dddd','Border'),('#313a38','Text')]):
 x=64+i*278;a+=rect(x,244,260,240,col,3)+t(x,521,lab,21,INK,600)+t(x,554,col,17,MUTED)
a+=rect(64,627,1372,163,'#f6f6f6',4)+t(96,672,'사용 예시',21,INK,600)+rect(96,701,1080,49,'white',0,'#d8dddd')+t(115,733,'가상 자료명',18,MUTED)+button(1200,701,202,'검색',DS,49)+safe_note(64,900)
save('ds-colors',1500,950,a,'컬러 역할 가이드 · 업무 브랜드·로고·문서명을 가상 항목으로 대체')
# Personal Kanban: preserve black/orange UI and column/card structure; use fictional cards.
KBG='#0f1115';KP='#191c22';KC='#20242b';KL='#303641';KT='#e3e9f0';KM='#8290a2';KO='#ff8900'
def kanban(state='before'):
 a=rect(0,0,1600,950,KBG,0)+t(24,42,'KANBAN BOARD',23,KT,800)+line(0,68,1600,68,KL)+t(28,108,'Kanban',16,KO,600)+t(152,108,'List',16,KM,500)+line(24,123,126,123,KO,2)
 cols=[('디자인',3),('퍼블리싱',3),('개발',2),('QA',1)]
 for i,(lab,count) in enumerate(cols):
  if state=='after': count += -1 if i==0 else 1 if i==1 else 0
  x=20+i*385;a+=rect(x,145,367,750,KP,10,KL)+t(x+18,180,f'{lab}: {count}',18,KT,700)+t(x+335,180,'×',20,KM)
  titles=[['새로운 앱 리디자인','개인 UI 점검','기록 카드 정리'],['빈 상태 개선','마이크로 인터랙션','반응형 웹 레이아웃'],['다단계 양식 디자인','가격 페이지 UI 만들기'],['UI/UX 및 정보 밀도 테스트']][i]
  if state=='after' and i==0: titles=titles[1:]
  if state=='after' and i==1: titles=['새로운 앱 리디자인']+titles
  yy=205
  for j,title in enumerate(titles):
   move=(i==0 and j==0 and state=='drag')
   if move:continue
   height=191 if j==0 else 110
   offset=95 if j==0 else 0
   a+=rect(x+13,yy,341,height,KC,7,KL)
   if j==0:
    # Only user-approved public/personal thumbnails; no internal screenshots or avatar photos.
    public=['assets/cases/pet-screens-480w.webp','assets/cases/after-pet-480w.webp','assets/pp/tescom/38-480w.webp','assets/pp/skyautonet/skyautonet06-480w.webp'][i]
    thumb=base64.b64encode((ROOT/'src'/public).read_bytes()).decode()
    a+=f'<image x="{x+14}" y="{yy+1}" width="339" height="95" href="data:image/webp;base64,{thumb}" preserveAspectRatio="xMidYMid slice"/>'
   a+=circle(x+28,yy+24+offset,3,['#49d4ca','#f350ad','#b8e25f','#a77cff'][i])+t(x+40,yy+29+offset,title,16,KT,600)+t(x+25,yy+55+offset,'개인 프로젝트 · 예시 작업 카드',13,KM)+line(x+24,yy+67+offset,x+326,yy+67+offset,KL)+t(x+25,yy+87+offset,'첨부 1    댓글 0',12,KM)
   for q in range(2):a+=circle(x+300+q*20,yy+84+offset,8,'#536176')
   yy+=height+16
  a+=rect(x+13,820,341,47,KP,6,KL)+t(x+184,850,'+ 작업 추가',14,KM,500,'middle')
 if state=='drag':
  x,y=402,239
  a+=rect(x,y,341,191,KC,7,KO)+t(x+21,y+40,'새로운 앱 리디자인',18,KT,600)+t(x+21,y+76,'디자인 → 퍼블리싱',15,KO)+t(x+21,y+114,'개인 프로젝트 · 이동할 예시 카드',13,KM)
  if state=='drag':a+=line(341,315,418,315,KO,3)+icon(376,300,'down',KO,24)
 a+=t(24,931,'개인 프로토타입 UI 구성 · 카드·인물·첨부 이미지는 예시 데이터',12,KM)
 return a
for name,state in [('board','before'),('move-before','before'),('move-drag','drag'),('move-after','after')]:save('kanban-'+name,1600,950,kanban(state),'개인 칸반 '+state+' · 원본의 어두운 보드와 주황 동작색')
print(f'Generated {len(list(OUT.glob("*.svg")))} data-only SVG samples in {OUT.relative_to(ROOT)}')
