#!/usr/bin/env python3
"""Generate the 'See it on your wall' tool page: room/index.html (from DATA in index.html)."""
import json, re, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
DATA = json.loads(re.search(r'const DATA=(\[.*?\]);\s*\n', src, re.S).group(1))
SLUG = lambda w: w.get('slug') or re.sub(r'^[a-z]+-', '', w['img'])

def real_size(w, iw, ih):
    """Return (width_cm, height_cm) keeping the photo's proportions."""
    s = w.get('size', '')
    m = re.match(r'\s*2\s*[×x]\s*(\d+)\s*[×x]\s*(\d+)', s)
    nums = [float(x) for x in re.findall(r'(\d+(?:\.\d+)?)\s*(?=[×x]|\s*cm)', s.split('·')[0])]
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        if ih >= iw:  # panels stacked vertically
            H = 2 * max(a, b); return H * iw / ih, H
        H = max(a, b) if a < b else min(a, b)
        return H * iw / ih, H
    if len(nums) >= 2:
        L = max(nums[0], nums[1])
        return (L, L * ih / iw) if iw >= ih else (L * iw / ih, L)
    return None

works = []
for c in DATA:
    for w in c['works']:
        if w.get('sold'): continue
        p = os.path.join(ROOT, 'img/room', w['img'] + '.webp')
        if not os.path.exists(p): continue
        iw, ih = Image.open(p).size
        rs = real_size(w, iw, ih)
        if not rs: continue
        works.append({'s': SLUG(w), 'ar': w['ar'], 'en': w['en'], 'img': w['img'], 'c_ar': c['ar'], 'c_en': c['en'],
                      'w': round(rs[0], 1), 'h': round(rs[1], 1), 'size': w.get('size', ''), 'price': w.get('price', '')})

ROOMS = [
    {'id': 'majlis', 'src': '/img/room/majlis.webp', 'ar': 'مجلس', 'en': 'Majlis', 'ppc': 2.4, 'cx': 0.5, 'cy': 0.38},
    {'id': 'minimal', 'src': '/img/room/minimal.webp', 'ar': 'ركن هادئ', 'en': 'Calm corner', 'ppc': 6.2, 'cx': 0.42, 'cy': 0.36},
]

HTML = r'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>شاهدوها على جداركم | Heba Eissa</title>
<meta name="description" content="See Heba Eissa's original paintings on your own wall, at their real size.">
<meta property="og:title" content="See it on your wall · شاهدوها على جداركم"><meta property="og:image" content="https://hebaeissa.art/img/room/majlis.webp">
<link rel="icon" href="/favicon.png">
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700&family=Cormorant+Garamond:ital@0;1&display=swap" rel="stylesheet">
<style>
@font-face{font-family:Jomhuria;src:url(/fonts/Jomhuria-Regular.ttf)}
:root{--ink:#3f2819;--muted:#8a6a55;--cream:#f4efe7;--line:#e2d6c6;--brown:#7a4a2a}
*{box-sizing:border-box}html,body{margin:0;background:var(--cream);color:var(--ink);font-family:Tajawal,sans-serif}
html[lang=en] body{direction:ltr}
.top{display:flex;align-items:center;justify-content:space-between;padding:14px 22px;border-bottom:1px solid var(--line);gap:12px}
.top a{color:var(--ink);text-decoration:none;font-size:14px}.top .lg{border:1px solid var(--ink);padding:4px 12px;background:none;font:inherit;font-size:13px;cursor:pointer;color:var(--ink)}
.head{text-align:center;padding:26px 18px 8px}.head h1{font-family:Jomhuria,serif;font-weight:400;font-size:64px;line-height:.75;margin:0}
html[lang=en] .head h1{font-family:'Cormorant Garamond',serif;font-size:44px;line-height:1.1}
.head p{color:var(--muted);margin:10px auto 0;max-width:620px;font-size:15px;line-height:1.7}
.app{max-width:1180px;margin:0 auto;padding:14px 18px 60px;display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:22px;align-items:start}
.stagew{position:relative;background:#e9e1d5;border:1px solid var(--line);overflow:hidden;touch-action:none;user-select:none;-webkit-user-select:none}
.stage{position:relative;width:100%}
.stage .bg{display:block;width:100%;height:auto;pointer-events:none}
.art{position:absolute;cursor:grab;filter:drop-shadow(0 10px 14px rgba(0,0,0,.33)) drop-shadow(0 2px 3px rgba(0,0,0,.25));touch-action:none}
.art.drag{cursor:grabbing}
.art img{display:block;width:100%;height:100%;pointer-events:none}
.meas{position:absolute;inset:0;display:none}.meas.on{display:block}
.meas svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.hd{position:absolute;width:30px;height:30px;margin:-15px 0 0 -15px;border-radius:50%;background:rgba(255,255,255,.9);border:3px solid #b3261e;cursor:grab;touch-action:none}
.panel{background:#fff;border:1px solid var(--line);padding:18px}
.panel h3{font-size:13px;letter-spacing:.06em;color:var(--muted);font-weight:500;margin:0 0 10px}
.sec{margin-bottom:20px}
.thumbs{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;max-height:212px;overflow:auto;padding:2px}
.thumbs button{border:1px solid var(--line);background:#faf7f2;padding:0;aspect-ratio:1;cursor:pointer;display:flex;align-items:center;justify-content:center;overflow:hidden}
.thumbs button img{max-width:100%;max-height:100%}
.thumbs button.on{outline:2px solid var(--brown);outline-offset:1px}
.info b{display:block;font-size:18px}.info span{display:block;color:var(--muted);font-size:13px;margin-top:3px;text-align:start}.info .lt{direction:ltr;unicode-bidi:isolate}
.row{display:flex;gap:8px;flex-wrap:wrap}
.btn{flex:1;border:1px solid var(--ink);background:none;color:var(--ink);padding:10px 8px;font:inherit;font-size:14px;cursor:pointer;text-align:center;text-decoration:none;min-width:90px}
.btn.on,.btn.solid{background:var(--ink);color:#fff}
.btn.wa{border-color:#1f7a4d;color:#1f7a4d}
.note{font-size:12.5px;color:var(--muted);line-height:1.7;margin:8px 0 0}
.calib{display:none;background:#fbf6ef;border:1px dashed #c9b49c;padding:12px;margin-top:10px;font-size:13.5px;line-height:1.7}
.calib.on{display:block}
.calib input{width:90px;padding:6px;font:inherit;border:1px solid var(--line);text-align:center}
input[type=range]{width:100%;accent-color:var(--brown)}
.small{font-size:12px;color:var(--muted)}
input[type=file]{display:none}
@media(max-width:900px){.app{grid-template-columns:1fr}.panel{padding:14px}.thumbs{grid-template-columns:repeat(5,1fr);max-height:none}.head h1{font-size:52px}}
</style>
</head>
<body>
<div class="top"><a href="/" id="home">← hebaeissa.art</a><button class="lg" id="lg">English</button></div>
<div class="head"><h1 id="t1"></h1><p id="t2"></p></div>
<div class="app">
 <div>
  <div class="stagew" id="sw"><div class="stage" id="stage"><img class="bg" id="bg" alt=""><div class="art" id="art"><img id="aimg" alt=""></div>
   <div class="meas" id="meas"><svg><line id="ml" stroke="#b3261e" stroke-width="3" stroke-dasharray="8 6"/></svg><div class="hd" id="h1"></div><div class="hd" id="h2"></div></div></div></div>
  <p class="note" id="priv"></p>
 </div>
 <div class="panel">
  <div class="sec"><h3 id="l_wall"></h3>
   <div class="row" id="rooms"></div>
   <div class="row" style="margin-top:8px"><label class="btn solid" for="file" id="l_up"></label><input type="file" id="file" accept="image/*"></div>
   <div class="calib" id="calib"><div id="l_cal"></div><div style="margin-top:8px;display:flex;gap:8px;align-items:center"><input type="number" id="cm" value="200" min="10" max="2000"> <span id="l_cm"></span><button class="btn solid" id="ok" style="flex:none;padding:6px 14px"></button></div></div>
   <div class="row" style="margin-top:8px"><button class="btn" id="mbtn"></button></div>
  </div>
  <div class="sec"><h3 id="l_pick"></h3><div class="thumbs" id="thumbs"></div></div>
  <div class="sec info" id="info"></div>
  <div class="sec"><h3 id="l_size"></h3><input type="range" id="zoom" min="40" max="250" value="100"><div class="small" id="zv"></div></div>
  <div class="row"><button class="btn" id="save"></button><a class="btn wa" id="wa" target="_blank" rel="noopener"></a></div>
 </div>
</div>
<script>
const W=__WORKS__,R=__ROOMS__;
const T={ar:{t1:'شاهدوها على جداركم',t2:'اختاروا اللوحة، وارفعوا صورة لجداركم، وشاهدوها بمقاسها الحقيقي قبل الاقتناء. اسحبوا اللوحة لتحريكها على الجدار.',wall:'الجدار',up:'صورة جداركم',pick:'اختاروا اللوحة',size:'تكبير وتصغير يدوي',real:'المقاس الحقيقي',save:'حفظ الصورة',wa:'استفسار عن اللوحة',m:'ضبط المقاس على صورتكم',
 cal:'ضعوا طرفي الخط الأحمر على شيء تعرفون عرضه في الصورة، مثل الكنبة أو الباب، ثم اكتبوا عرضه الحقيقي.',cm:'سم',ok:'اعتماد',priv:'صورتكم تبقى على جهازكم ولا تُرفع إلى أي مكان. المقاس تقريبي ويعتمد على ضبط القياس.',
 waT:w=>`مرحباً، شاهدت لوحة «${w.ar}» على جداري في أداة «شاهدوها على جداركم»، وأودّ الاستفسار عنها`,col:'من',lg:'English',home:'← hebaeissa.art'},
 en:{t1:'See it on your wall',t2:'Choose a painting, upload a photo of your wall, and see it at its real size before acquiring. Drag the painting to move it.',wall:'The wall',up:'Photo of your wall',pick:'Choose a painting',size:'Manual resize',real:'real size',save:'Save image',wa:'Inquire about this work',m:'Set the scale on your photo',
 cal:'Place the two ends of the red line on something whose width you know (a sofa, a door), then type its real width.',cm:'cm',ok:'Apply',priv:'Your photo stays on your device and is never uploaded. Size is approximate and depends on the scale you set.',
 waT:w=>`Hello, I viewed “${w.en}” on my wall with the “See it on your wall” tool and would like to inquire about it`,col:'From',lg:'العربية',home:'← hebaeissa.art'}};
let L;try{L=localStorage.getItem('lang')||((navigator.language||'').startsWith('ar')?'ar':'en')}catch(e){L='ar'}
const $=i=>document.getElementById(i);
let room=R[0],ppc=room.ppc,cur=W[0],zoom=1,pos={x:.5,y:.38},bgW=1,bgH=1,custom=null;
const q=new URLSearchParams(location.search).get('w');if(q){const f=W.find(x=>x.s==q);if(f)cur=f}
function txt(){const t=T[L];document.documentElement.lang=L;document.documentElement.dir=L=='ar'?'rtl':'ltr';
 $('t1').textContent=t.t1;$('t2').textContent=t.t2;$('l_wall').textContent=t.wall;$('l_up').textContent=t.up;$('l_pick').textContent=t.pick;$('l_size').textContent=t.size;
 $('save').textContent=t.save;$('l_cal').textContent=t.cal;$('l_cm').textContent=t.cm;$('ok').textContent=t.ok;$('priv').textContent=t.priv;$('mbtn').textContent=t.m;$('lg').textContent=t.lg;
 $('rooms').innerHTML=R.map(r=>`<button class="btn${!custom&&r.id==room.id?' on':''}" data-r="${r.id}">${r[L]}</button>`).join('');
 $('rooms').querySelectorAll('button').forEach(b=>b.onclick=()=>setRoom(R.find(r=>r.id==b.dataset.r)));
 $('thumbs').innerHTML=W.map(w=>`<button data-s="${w.s}" class="${w===cur?'on':''}" title="${w[L]}"><img loading="lazy" src="/img/${w.img}-s.webp" alt="${w[L]}"></button>`).join('');
 $('thumbs').querySelectorAll('button').forEach(b=>b.onclick=()=>{cur=W.find(x=>x.s==b.dataset.s);zoom=1;$('zoom').value=100;txt();draw()});info()}
function info(){const t=T[L];$('info').innerHTML=`<b>${cur[L]}</b><span>${t.col} ${L=='ar'?cur.c_ar:cur.c_en}</span><span class="lt">${cur.size}</span><span class="lt">${cur.price||''}</span>`;
 $('wa').textContent=t.wa;$('wa').href='https://wa.me/966595240253?text='+encodeURIComponent(t.waT(cur));
 $('zv').textContent=`${Math.round(cur.w*zoom)} × ${Math.round(cur.h*zoom)} ${t.cm}${zoom==1?' · '+t.real:''}`}
function setRoom(r){custom=null;room=r;ppc=r.ppc;pos={x:r.cx,y:r.cy};$('meas').classList.remove('on');$('calib').classList.remove('on');$('bg').src=r.src;txt()}
$('bg').onload=()=>{bgW=$('bg').naturalWidth;bgH=$('bg').naturalHeight;draw()};
function draw(){const sw=$('stage').clientWidth,k=sw/bgW;const a=$('art');
 const w=cur.w*zoom*ppc*k,h=cur.h*zoom*ppc*k;a.style.width=w+'px';a.style.height=h+'px';
 a.style.left=(pos.x*sw-w/2)+'px';a.style.top=(pos.y*$('stage').clientHeight-h/2)+'px';$('aimg').src='/img/room/'+cur.img+'.webp';info()}
window.addEventListener('resize',draw);
// drag painting
(function(){const a=$('art');let d=null;a.addEventListener('pointerdown',e=>{a.setPointerCapture(e.pointerId);a.classList.add('drag');d={x:e.clientX,y:e.clientY,p:{...pos}}});
 a.addEventListener('pointermove',e=>{if(!d)return;const s=$('stage');pos.x=Math.min(1,Math.max(0,d.p.x+(e.clientX-d.x)/s.clientWidth));pos.y=Math.min(1,Math.max(0,d.p.y+(e.clientY-d.y)/s.clientHeight));draw()});
 const up=()=>{d=null;a.classList.remove('drag')};a.addEventListener('pointerup',up);a.addEventListener('pointercancel',up)})();
$('zoom').oninput=e=>{zoom=e.target.value/100;draw()};
// upload
$('file').onchange=e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f);custom=u;$('bg').src=u;pos={x:.5,y:.4};
 $('bg').onload=()=>{bgW=$('bg').naturalWidth;bgH=$('bg').naturalHeight;ppc=bgW/300;txt();draw();openMeas()}};
// measuring
let m1={x:.3,y:.7},m2={x:.7,y:.7};
function drawMeas(){const s=$('stage'),W2=s.clientWidth,H2=s.clientHeight;[['h1',m1],['h2',m2]].forEach(([id,m])=>{$(id).style.left=m.x*W2+'px';$(id).style.top=m.y*H2+'px'});
 const l=$('ml');l.setAttribute('x1',m1.x*W2);l.setAttribute('y1',m1.y*H2);l.setAttribute('x2',m2.x*W2);l.setAttribute('y2',m2.y*H2)}
function openMeas(){$('meas').classList.add('on');$('calib').classList.add('on');drawMeas()}
$('mbtn').onclick=openMeas;
['h1','h2'].forEach(id=>{const h=$(id);let on=false;h.addEventListener('pointerdown',e=>{h.setPointerCapture(e.pointerId);on=true;e.stopPropagation()});
 h.addEventListener('pointermove',e=>{if(!on)return;const r=$('stage').getBoundingClientRect();const m=id=='h1'?m1:m2;m.x=Math.min(1,Math.max(0,(e.clientX-r.left)/r.width));m.y=Math.min(1,Math.max(0,(e.clientY-r.top)/r.height));drawMeas()});
 h.addEventListener('pointerup',()=>on=false)});
$('ok').onclick=()=>{const cm=parseFloat($('cm').value);if(!(cm>0))return;const dx=(m2.x-m1.x)*bgW,dy=(m2.y-m1.y)*bgH;ppc=Math.hypot(dx,dy)/cm;zoom=1;$('zoom').value=100;$('meas').classList.remove('on');$('calib').classList.remove('on');draw()};
// save composite
$('save').onclick=()=>{const c=document.createElement('canvas');c.width=bgW;c.height=bgH;const x=c.getContext('2d');x.drawImage($('bg'),0,0,bgW,bgH);
 const w=cur.w*zoom*ppc,h=cur.h*zoom*ppc,l=pos.x*bgW-w/2,t=pos.y*bgH-h/2;x.save();x.shadowColor='rgba(0,0,0,.35)';x.shadowBlur=w*.05;x.shadowOffsetY=w*.025;x.drawImage($('aimg'),l,t,w,h);x.restore();
 c.toBlob(b=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='heba-eissa-'+cur.s+'-on-my-wall.jpg';a.click()},'image/jpeg',.92)};
$('lg').onclick=()=>{L=L=='ar'?'en':'ar';try{localStorage.setItem('lang',L)}catch(e){}txt();draw()};
txt();setRoom(R[0]);
</script>
</body>
</html>
'''
os.makedirs(os.path.join(ROOT, 'room'), exist_ok=True)
open(os.path.join(ROOT, 'room/index.html'), 'w', encoding='utf-8').write(
    HTML.replace('__WORKS__', json.dumps(works, ensure_ascii=False)).replace('__ROOMS__', json.dumps(ROOMS, ensure_ascii=False)))
print('room tool:', len(works), 'works')
for w in works: print(' ', w['s'], w['w'], 'x', w['h'])
