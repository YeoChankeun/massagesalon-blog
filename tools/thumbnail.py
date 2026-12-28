# 썸네일·정보카드 새 디자인: python th.py <A|B>
import sys,json,base64,io,subprocess,os
from PIL import Image
S='/tmp/claude-0/s/443828685979/scratchpad'
P={'yunji':('분당 서현역 속눈썹펌','윤지살롱','일반펌 3만 원','화요일 휴무 · 1인실 · 주차 가능',('#fde8ec','#e0567c','#43202e'),[('위치','분당구 서현동'),('시간','오전 10시~밤 10시','토요일은 11시부터'),('가격','일반펌 3만 원','피부 첫 체험 4만 5천 원'),('주차','가능'),('휴무','화요일')]),
'boda':('동탄 반송동 왁싱','보다에스테틱','브라질리언 5만 원','주말 영업 · 1인실 · 커플실',('#e6f1e6','#3f8f63','#1d3a2b'),[('위치','동탄 반송동'),('시간','평일 11시~저녁 8시','주말 11시~오후 5시'),('가격','브라질리언 5만 원','목·어깨·등 60분 8만 원'),('주차','가능'),('시설','1인실, 커플실')]),
'skin':('안산 월피동 피부관리','미녀들의|스킨엔바디','베이직 80분 5만 원','여성전용 1인샵 · 밤 11시까지',('#ffeadb','#e2703a','#4a2617'),[('위치','안산 상록구 월피동'),('시간','오전 10시 반~밤 11시'),('가격','베이직 80분 5만 원','등관리 80분 7만 원'),('휴무','일·월요일'),('대상','여성전용')]),
'lavender':('의정부 민락동 스웨디시','라벤더테라피','60분 12만 원','무료 주차 · 개인 샤워실 · 커플실',('#ece6fa','#7a55c7','#2e1f55'),[('위치','의정부 민락동'),('시간','매장에 문의'),('가격','40분 9만 원','60분 12만 원'),('주차','무료'),('시설','개인 샤워실, 커플실')]),
'king':('양산 물금 스웨디시','더킹테라피','60분 16만 원','새벽 3시까지 · 1인실 · 2시간 주차',('#f6ead6','#b0702a','#3a2413'),[('위치','증산역 1번 출구','걸어서 6~8분'),('시간','낮 12시~새벽 3시'),('가격','스웨디시 60분','할인가 16만 원'),('주차','지하 2시간 무료'),('예약','전화 예약 후 방문')])}
def pic(k):
    f=f'{S}/raw5/{k}1.png'
    if not os.path.exists(f): f=f'{S}/raw4/'+{'yunji':'y1','boda':'b1','skin':'m1','lavender':'l1','king':'y3'}[k]+'.png'
    b=io.BytesIO();Image.open(f).convert('RGB').save(b,'JPEG',quality=92);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
W='/tmp/claude-0/s/443828685979/scratchpad/ft/pretendard/package/dist/web/static/woff2/Pretendard-'
L='<meta charset=utf-8><style>'+''.join(f'@font-face{{font-family:P;font-weight:{w};src:url(file://{W}{n}.woff2)}}' for w,n in((600,'SemiBold'),(700,'Bold'),(900,'Black')))+'</style>'+''.join(f'<link rel=stylesheet href="bm/{x}/package/index.css">' for x in('jua','do-hyeon','bagel-fat-one'))
B='*{box-sizing:border-box;margin:0}body{width:1080px;height:1080px;overflow:hidden;position:relative;word-break:keep-all}'
H={}
for k,(area,nm,price,sub,(bg,ac,ink),rows) in P.items():
    n=nm.split('|');ln=max(map(len,n));im=pic(k);h1='<br>'.join(n)
    ai='<i class=ai>AI 이미지</i>';aic='.ai{position:absolute;font:700 20px P;color:#fff;background:#0008;padding:7px 14px;border-radius:20px;z-index:3}'
    fa=min(176,int(900/ln)) if len(n)<2 else 138
    # A: 사진을 꽉 채우고 아래에 큰 글자
    H[k+'-A']=L+f"<style>{B}{aic}.ai{{right:36px;top:36px}}.p{{position:absolute;inset:0;background:url({im}) center/cover}}.g{{position:absolute;inset:0;background:linear-gradient(180deg,#0000 30%,{ink}d9 72%,{ink} 100%)}}.t{{position:absolute;left:64px;right:64px;bottom:64px;color:#fff}}.a{{display:inline-block;font:700 40px P;background:{ac};padding:12px 28px;border-radius:44px}}h1{{font:900 {fa}px/1.05 P;margin:22px 0 18px;letter-spacing:-6px}}.b{{font:700 40px P}}.m{{position:absolute;left:36px;top:36px;font:700 29px P;color:{ink};background:#fffd;padding:10px 24px;border-radius:30px}}</style><div class=p></div><div class=g></div>{ai}<div class=m>마사지살롱</div><div class=t><div class=a>{area}</div><h1>{h1}</h1><div class=b>{sub}</div></div>"
    # B: 아치 모양 사진과 파스텔 배경, 가격 스티커
    fb=min(160,int(940/ln)) if len(n)<2 else 122
    H[k+'-B']=L+f"<style>{B}{aic}body{{background:{bg};color:{ink};text-align:center}}.ai{{left:50%;transform:translateX(-50%);top:{490 if len(n)>1 else 580}px}}.p{{position:absolute;left:150px;top:56px;width:780px;height:{500 if len(n)>1 else 590}px;border-radius:390px 390px 36px 36px;background:url({im}) center/cover;box-shadow:0 0 0 12px #fff,0 0 0 16px {ac}55}}.s{{position:absolute;right:52px;top:330px;width:250px;height:250px;border-radius:50%;background:{ac};color:#fff;display:flex;align-items:center;justify-content:center;font:700 39px/1.25 P;transform:rotate(8deg);border:8px solid #fff;padding:16px}}.t{{position:absolute;left:0;right:0;top:{578 if len(n)>1 else 684}px}}.a{{font:700 44px P;color:{ac}}}h1{{font:900 {fb}px/1.05 P;letter-spacing:-6px;margin:8px 0 14px}}.b{{font:700 39px P}}.m{{position:absolute;left:0;right:0;bottom:28px;font:700 26px P;color:{ink}99}}</style><div class=p></div>{ai}<div class=s><span>{'<br>'.join([' '.join(price.split()[:-2]),' '.join(price.split()[-2:])] if price[-1]=='원' else price.split())}</span></div><div class=t><div class=a>{area}</div><h1>{h1}</h1><div class=b>{sub}</div></div><div class=m>마사지살롱</div>"
    IC={'위치':'📍','시간':'⏰','가격':'💰','주차':'🚗','휴무':'🌙','시설':'🛁','대상':'💗','예약':'📞'}
    H[k+'-C']=L+f"<style>{B}body{{background:{bg};color:{ink};padding:52px 56px;text-align:center}}.a{{font:700 35px P;color:{ac}}}h1{{font:900 {76 if ln<7 else 66}px P;letter-spacing:-1px;margin:2px 0 26px}}.w{{background:#fff;border-radius:44px;padding:14px 46px}}.r{{display:flex;align-items:center;height:146px;text-align:left}}.r+.r{{border-top:3px dashed {ac}40}}.e{{font-size:52px;width:92px}}.r b{{width:150px;font:700 37px P;color:{ac}}}.r span{{font:700 42px/1.25 P}}.m{{position:absolute;left:0;right:0;bottom:30px;font:700 26px P;color:{ink}99}}</style><div class=a>{area}</div><h1>{''.join(n)} 한눈에 보기</h1><div class=w>{''.join(f'<div class=r><div class=e>{IC[r[0]]}</div><b>{r[0]}</b><span>{chr(60)+chr(98)+chr(114)+chr(62) and '<br>'.join(r[1:])}</span></div>' for r in rows)}</div><div class=m>2026년 12월 정보 기준 · 마사지살롱</div>"
for a,h in H.items():open(f'{S}/{a}.html','w').write(h)
js="const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:1080,height:1080}});const K="+json.dumps(list(H))+";await Promise.all([0,1,2].map(async z=>{const p=await c.newPage();for(let i=z;i<K.length;i+=3){await p.goto('file://"+S+"/'+K[i]+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);const o=await p.evaluate(()=>[...document.querySelectorAll('h1,.b,.r span')].filter(e=>e.scrollWidth>e.clientWidth+2||e.getBoundingClientRect().right>1080).length);if(o)console.log('overflow',K[i]);await p.screenshot({path:'"+S+"/'+K[i]+'.jpg',type:'jpeg',quality:91})}}));await b.close()})()"
open(S+'/th.js','w').write(js);r=subprocess.run(['node',S+'/th.js'],capture_output=True,text=True);print(r.stdout,r.stderr[-300:])
a=Image.new('RGB',(2000,1200))
for i,k in enumerate(P):
    for j,t in enumerate('ABC'):a.paste(Image.open(f'{S}/{k}-{t}.jpg').resize((400,400)),(i*400,j*400))
a.save(S+'/th.jpg')
