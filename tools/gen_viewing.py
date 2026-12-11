#!/usr/bin/env python3
"""Generate Viewing Room pages from DATA in index.html + tools/viewing_texts.json.
Site:    python3 tools/gen_viewing.py            -> viewing/index.html, viewing/<id>/index.html
Preview: python3 tools/gen_viewing.py --preview DIR  (landing at DIR/index.html, rooms at DIR/viewing/<id>/)
"""
import json, re, os, sys, html, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
DATA = json.loads(re.search(r'const DATA=(\[.*?\]);\s*\n', src, re.S).group(1))
TX = json.load(open(os.path.join(ROOT, 'tools/viewing_texts.json'), encoding='utf-8'))
CSS = open(os.path.join(ROOT, 'tools/viewing.css'), encoding='utf-8').read()
PAY = 'https://bentalwardacademy.art/products/%D8%A8%D8%B7%D8%A7%D9%82%D8%A9-%D8%A7%D9%82%D8%AA%D9%86%D8%A7%D8%A1-%D8%B9%D9%85%D9%84-%D9%81%D9%86%D9%8A-%D8%A3%D8%B5%D9%84%D9%8A-1771172179'
WA = 'https://wa.me/966595240253?text='
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
E = html.escape
SLUG = lambda w: w.get('slug') or re.sub(r'^[a-z]+-', '', w['img'])
WAICON = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .1-3.3-.8-2.8-1.1-4.5-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.3 0 .5l-.4.6-.3.4c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.4 2.4 1.5.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.7-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.1 1.2z"/></svg>'

EXTRA_CSS = """
.bar a{color:inherit;text-decoration:none}.bar nav{display:flex;gap:22px;align-items:center;font-size:14px}
.facts small{display:block;color:var(--accent);margin-top:6px}
.gd{margin-top:12px}
.rooms{max-width:1180px;margin:auto;padding:0 24px 120px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:34px}
.room{position:relative;display:block;color:#f4ece1;text-decoration:none;overflow:hidden;background:var(--night);aspect-ratio:4/5}
.room img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.62;transition:transform 1.6s ease,opacity .8s}
.room:hover img{transform:scale(1.05);opacity:.5}
.room:after{content:"";position:absolute;inset:0;background:linear-gradient(transparent 35%,rgba(31,22,17,.9))}
.room div{position:absolute;inset:auto 0 0 0;z-index:2;padding:34px 32px}
.room .lbl{color:#e8d2a8}
.room h2{font-family:Jomhuria,serif;font-weight:400;font-size:84px;line-height:.62;margin:22px 0 10px}
.room .en{color:#e8d2a8;font-size:20px}
.room p{margin:14px 0 0;font-size:14px;color:#e2d3bd}
.room b{display:inline-block;margin-top:18px;border:1px solid var(--gold);padding:8px 20px;font-weight:400;font-size:14px}
@media(max-width:820px){.rooms{grid-template-columns:1fr}.room h2{font-size:70px}.bar nav span{display:none}}
"""

def head(P, title, desc, img):
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Heba Eissa Fine Art">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="https://hebaeissa.art/{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{P}favicon.png">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;1,400&family=Jost:wght@400;500&family=Tajawal:wght@400;500&display=swap" rel="stylesheet">
<style>{CSS.replace('url(fonts/', 'url(' + P + 'fonts/')}{EXTRA_CSS}</style>
</head>
<body>
'''

def bar(P, home, rooms_href, title):
    return f'''<header class="bar" id="bar"><a href="{rooms_href}"><b>{E(title)}</b></a><nav><a href="{rooms_href}">غرف العرض</a><span class="lbl"><a href="{home}">hebaeissa.art</a></span></nav><i class="prog" id="prog"></i></header>
'''

SCRIPT = '''<div class="lb" id="lb"><img alt=""></div>
<script>{
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}}),{threshold:.12});
document.querySelectorAll('.rv').forEach(el=>io.observe(el));
const vo=new IntersectionObserver(es=>es.forEach(e=>{const v=e.target;if(e.isIntersecting){v.play().catch(()=>{})}else v.pause()}),{threshold:.35});
document.querySelectorAll('video').forEach(v=>{vo.observe(v);const parts=(v.dataset.parts||'').split('|').filter(Boolean);if(parts.length>1){let i=0;v.loop=false;v.addEventListener('ended',()=>{i=(i+1)%parts.length;v.src=parts[i];v.play().catch(()=>{})})}});
const bar=document.getElementById('bar'),prog=document.getElementById('prog'),dark=!!document.querySelector('.open');
const sc=()=>{bar.classList.toggle('solid',!dark||scrollY>innerHeight*.8);prog.style.width=(scrollY/Math.max(1,document.body.scrollHeight-innerHeight)*100)+'%'};
addEventListener('scroll',sc,{passive:true});sc();
const lb=document.getElementById('lb');
document.addEventListener('click',e=>{const z=e.target.dataset&&e.target.dataset.z;if(z){lb.querySelector('img').src=z;lb.classList.add('on')}else if(e.target.closest('#lb'))lb.classList.remove('on')});
}</script>
</body>
</html>
'''

def main_img(w):
    return f"img/hd/{w['img']}.webp" if w.get('hd') else f"img/{w['img']}.webp"

def room(c, P, home, rooms_href, skip_video=set(), X=None):
    X = X or P
    t = TX.get(c['id'], {})
    ws = {w['img']: w for w in c['works']}
    order = [ws[i] for i in t.get('order', [])] or c['works']
    n_av = sum(1 for w in order if not w.get('sold'))
    hero = t.get('hero') or c['cover']
    hero_src = f"img/hd/{hero}.webp" if os.path.exists(os.path.join(ROOT, f"img/hd/{hero}.webp")) else f"img/{hero}.webp"
    name = c['ar'].replace('مجموعة ', '')
    main = name.split(' (')[0]
    sub = name[len(main):].strip(' ()')
    out = head(P, f"Viewing Room — {c['ar']} | Heba Eissa", t.get('intro_en', c['en']), hero_src)
    out += bar(P, home, rooms_href, main)
    out += f'''<section class="open">
 <img src="{P}{hero_src}" alt="">
 <div class="in">
  <div class="lbl">Viewing Room</div>
  <h1>{E(main)}</h1>
  <div class="sub">{E(sub) if sub else ''}<span class="en">{E(c['en'])}</span></div>
  <div class="meta"><span>هبة عيسى · Heba Eissa</span><span>{str(len(order)).translate(AR)} أعمال</span><span>{'متاح للاقتناء ' + str(n_av).translate(AR) if n_av else 'المجموعة مقتناة بالكامل'}</span></div>
 </div>
 <div class="cue"><span class="lbl">Scroll</span><i></i></div>
</section>
'''
    if t.get('intro_ar'):
        out += f'''<section class="intro rv">
 <div class="lbl">About the collection</div>
 <p>{E(t['intro_ar'])}</p>
 <p class="en">{E(t.get('intro_en', ''))}</p>
 <div class="orn"></div>
</section>
'''
    out += '<nav class="idx rv">' + ''.join(f'<a href="#{SLUG(w)}"><img src="{P}img/{w["img"]}-s.webp" alt="">{E(w["ar"])}</a>' for w in order) + '</nav>\n<main>\n'
    total = len(order)
    for k, w in enumerate(order, 1):
        if t.get('pause_before') == w['img']:
            out += f'<section class="pause"><blockquote class="rv">«{E(t["pause"])}»<cite>هبة عيسى</cite></blockquote></section>\n'
        wall = TX['works'].get(w['img'])
        msg = urllib.parse.quote(f"أهلًا، شاهدت غرفة عرض «{name}» وأود الاستفسار عن عمل «{w['ar']}»")
        size = w['size']
        if w.get('sold'):
            act = '<span class="sold"><i></i>مقتناة · Acquired</span>'
        else:
            act = (f'<span class="price">{E(w["price"])}</span>' if w.get('price') else '') + \
                  f'<a class="btn dark" href="{WA}{msg}" target="_blank" rel="noopener">{WAICON}استفسار عن العمل</a>' + \
                  f'<a class="btn" href="{PAY}" target="_blank" rel="noopener">إتمام الاقتناء</a>'
        guide = f'<a class="btn gd" href="{X}{w["guide"].lstrip("/")}" target="_blank" rel="noopener">دليل المقتني · PDF</a>' if w.get('guide') else ''
        note = f'<small>{E(w["note_ar"])}</small>' if w.get('note_ar') else ''
        out += f'''<section class="work" id="{SLUG(w)}">
 <div class="num lbl">{k:02d} / {total:02d}</div>
 <div class="hang rv"><img src="{P}{main_img(w)}" alt="{E(w['ar'])}" data-z="{P}{main_img(w)}"></div>
 <div class="label rv">
  <div><h2>{E(w['ar'])}</h2><span class="en">{E(w['en'])}</span>
   <div class="facts"><b dir="ltr">{E(size)}</b>{('<br>' + w['year']) if w.get('year') else ''}{note}<br><a href="{X}works/{SLUG(w)}/" style="color:inherit">صفحة العمل ←</a></div></div>
  <div>{f'<p class="wall">{E(wall[0])}</p><span class="en">{E(wall[1])}</span>' if wall else ''}
   <div class="act">{act}</div>{guide}
  </div>
 </div>
'''
        if w.get('vid') and w['vid'] not in skip_video:
            parts = [f"{P}video/{w['vid']}-{i}.mp4" for i in range(1, w['vp'] + 1)] if w.get('vp') else [f"{P}video/{w['vid']}.mp4"]
            out += f' <figure class="film rv"><video src="{parts[0]}" data-parts="{"|".join(parts)}" muted loop playsinline preload="metadata"></video><figcaption>جولة قريبة حول العمل</figcaption></figure>\n'
        if w.get('v') and w['img'] in ('muttasila-i-am-waiting-for-you',):
            vs = ''.join(f'<img src="{P}img/v/{w["img"]}-{i}.webp" data-z="{P}img/v/{w["img"]}-{i}.webp" loading="lazy" alt="" style="aspect-ratio:auto;object-fit:contain">' for i in range(1, w['v'] + 1))
            out += f' <div class="dt rv"><h4>مع الفنانة · With the artist</h4><div class="row" style="grid-template-columns:repeat({min(w["v"],2)},1fr)">{vs}</div></div>\n'
        if w.get('d'):
            imgs = ''.join(f'<img src="{P}img/d/{w["img"]}-{i}-s.webp" data-z="{P}img/d/{w["img"]}-{i}.webp" loading="lazy" alt="">' for i in range(1, w['d'] + 1))
            out += f' <div class="dt rv"><h4>تفاصيل عن قرب · Details</h4><div class="row" style="grid-template-columns:repeat({w['d']},1fr)">{imgs}</div></div>\n'
        out += '</section>\n'
    out += f'''</main>
<section class="end rv">
 <div class="lbl" style="color:var(--accent)">Thank you for viewing</div>
 <h3>شكرًا للمشاهدة</h3>
 <p>للاستفسار عن أي عمل تواصلوا معنا مباشرة، أو انضموا لقائمة المقتنين ليصلكم كل عمل جديد أولًا.</p>
 <div class="act">
  <a class="btn dark" href="{WA}{urllib.parse.quote(f'أهلًا، شاهدت غرفة عرض «{name}»')}" target="_blank" rel="noopener">{WAICON}تواصلوا عبر واتساب</a>
  <a class="btn" href="{rooms_href}">غرف العرض الأخرى</a>
  <a class="btn" href="{home}#/contact">انضموا لقائمة المقتنين</a>
 </div>
 <div class="sig"><b>هبة عيسى</b>Heba Eissa · hebaeissa.art · @t_h_e_h_e_b_a</div>
</section>
'''
    return out + SCRIPT

def landing(P, home, room_href):
    cs = {c['id']: c for c in DATA}
    out = head(P, 'Viewing Room | Heba Eissa — غرفة العرض', 'Walk through each collection by Heba Eissa, one work at a time.', 'og.jpg')
    out += bar(P, home, '#', 'غرفة العرض')
    out += '''<section class="intro rv" style="padding-top:170px">
 <div class="lbl">Viewing Room</div>
 <h1 style="font-family:Jomhuria,serif;font-weight:400;font-size:clamp(110px,16vw,170px);line-height:.6;margin:40px 0 10px">غرفة العرض</h1>
 <p>اختاروا مجموعة وادخلوا غرفتها: كل عمل معلّق على حائطه، بحكايته وتفاصيله عن قرب وجولة الفيديو حوله.</p>
 <p class="en">Choose a collection and step into its room: each work on its own wall, with its story, close-up details and a video tour.</p>
 <div class="orn"></div>
</section>
<section class="rooms">
'''
    for cid in TX['_rooms_order']:
        c = cs[cid]; t = TX.get(cid, {})
        hero = t.get('hero') or c['cover']
        hs = f"img/hd/{hero}.webp" if os.path.exists(os.path.join(ROOT, f"img/hd/{hero}.webp")) else f"img/{hero}.webp"
        n = len(c['works'])
        out += f'''<a class="room rv" href="{room_href(cid)}"><img src="{P}{hs}" alt="" loading="lazy"><div><span class="lbl">Viewing Room</span><h2>{E(c['ar'].replace('مجموعة ', '').split(' (')[0])}</h2>{('<p style="font-size:17px;margin:0 0 6px">' + E(c['ar'].split('(')[1].rstrip(')')) + '</p>') if '(' in c['ar'] else ''}<span class="en">{E(c['en'])}</span><p>{str(n).translate(AR)} أعمال</p><b>ادخلوا الغرفة</b></div></a>
'''
    out += '''</section>
<section class="end rv" style="padding-top:40px"><div class="sig"><b>هبة عيسى</b>Heba Eissa · hebaeissa.art · @t_h_e_h_e_b_a</div></section>
'''
    return out + SCRIPT

def write(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--preview':
        D = sys.argv[2]; skip = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else set()
        write(f'{D}/index.html', landing('', 'https://hebaeissa.art/', lambda cid: f'viewing/{cid}/index.html'))
        for c in DATA:
            if c['id'] in TX['_rooms_order']:
                write(f'{D}/viewing/{c["id"]}/index.html', room(c, '../../', 'https://hebaeissa.art/', '../../index.html', skip, 'https://hebaeissa.art/'))
    else:
        write(os.path.join(ROOT, 'viewing/index.html'), landing('../', '/', lambda cid: f'/viewing/{cid}/'))
        for c in DATA:
            if c['id'] in TX['_rooms_order']:
                write(os.path.join(ROOT, f'viewing/{c["id"]}/index.html'), room(c, '../../', '/', '/viewing/', set()))
    print('ok')
