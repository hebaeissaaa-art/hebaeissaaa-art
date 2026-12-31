#!/usr/bin/env python3
"""Generate provenance pages («سيرة اللوحة»): /a/<CODE>/index.html for every work in DATA that has a "code".
The QR on the back label and on the certificate opens this page.
Run after any change to DATA:  python3 tools/gen_provenance.py"""
import re, json, os, html, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(R, 'index.html'), encoding='utf-8').read()
D = json.loads(re.search(r'const DATA=(\[.*?\]);\n', s, re.S).group(1))
out = os.path.join(R, 'a')
if os.path.isdir(out): shutil.rmtree(out)
e = lambda x: html.escape(str(x or ''), quote=True)
slug = lambda w: w.get('slug') or re.sub(r'^[a-z]+-', '', w['img'])

CSS = """:root{--bg:#f6f2eb;--paper:#fbf8f3;--ink:#4e3324;--mute:#8c7262;--line:#ddd4c8;--accent:#8a5a3c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:Tajawal,sans-serif;font-size:17px;line-height:1.8}
@font-face{font-family:Jomhuria;src:url(/fonts/Jomhuria-Regular.ttf) format("truetype");font-display:swap}
a{color:inherit}img{display:block;max-width:100%}
.top{display:flex;justify-content:space-between;align-items:center;padding:14px 22px;border-bottom:1px solid var(--line)}
.top a{text-decoration:none}.brand{font-family:"Cormorant Garamond",serif;font-size:21px;letter-spacing:.06em}
.ui{font-family:Jost,sans-serif;letter-spacing:.16em;text-transform:uppercase;font-size:11.5px;color:var(--mute)}
main{max-width:860px;margin:0 auto;padding:34px 20px 70px}
.kick{text-align:center}.kick .ui{display:block;margin-bottom:6px}
h1{font-family:Jomhuria,serif;font-weight:400;font-size:84px;line-height:1;margin:0;text-align:center}
.en{font-family:"Cormorant Garamond",serif;font-style:italic;font-size:22px;text-align:center;margin:2px 0 26px;color:var(--mute)}
.art{background:var(--paper);padding:22px;border:1px solid var(--line);margin:0 auto 34px;max-width:560px}
h2{font-family:Jomhuria,serif;font-weight:400;font-size:48px;line-height:1;margin:38px 0 12px;border-bottom:1px solid var(--line);padding-bottom:6px}
h2 small{font-family:Jost,sans-serif;font-size:11.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--mute);margin-inline-start:10px}
table{width:100%;border-collapse:collapse}td{padding:9px 4px;border-bottom:1px solid var(--line);vertical-align:top}
td.k{color:var(--mute);width:36%}td.v{font-weight:500}.ltr{direction:ltr;unicode-bidi:isolate;font-family:Jost,sans-serif;font-size:15px;letter-spacing:.05em}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.grid img{width:100%;aspect-ratio:3/4;object-fit:cover}
.soon{color:var(--mute);font-style:italic}
.btn{display:inline-block;margin-top:6px;padding:10px 20px;border:1px solid var(--ink);text-decoration:none;font-size:15px}
.coa{background:var(--paper);border:1px solid var(--line);padding:18px 20px;text-align:center}
.coa b{display:block;font-family:Jost,sans-serif;letter-spacing:.12em;font-size:16px;direction:ltr;margin-top:4px}
footer{text-align:center;padding:26px;border-top:1px solid var(--line);color:var(--mute);font-size:14px}
@media(max-width:600px){h1{font-size:64px}.grid{grid-template-columns:repeat(2,1fr)}}"""

n = 0
for c in D:
    for w in c['works']:
        code = w.get('code')
        if not code: continue
        sl = slug(w); nd = w.get('d', 0)
        size, _, medium = (w.get('size', '').partition(' · '))
        coll = c['ar']
        status = 'مقتناة · Acquired' if w.get('sold') else 'متاحة للاقتناء · Available'
        rows = [('كود العمل · Code', f'<span class="ltr">{e(code)}</span>'),
                ('الفنانة · Artist', 'هبة عيسى · Heba Eissa'),
                ('المجموعة · Collection', f'{e(coll)} · {e(c["en"])}'),
                ('سنة الإنجاز · Year', f'<span class="ltr">{e(w.get("year"))}</span>'),
                ('المقاس · Size', f'<span class="ltr">{e(size)}</span>'),
                ('الخامة والتفاصيل · Medium', f'<span class="ltr">{e(medium)}</span>' if medium else '—'),
                ('نوع العمل · Edition', 'عمل أصلي فريد · قطعة واحدة — Original, one of a kind'),
                ('الحالة · Status', status)]
        card = ''.join(f'<tr><td class="k">{k}</td><td class="v">{v}</td></tr>' for k, v in rows)
        story = (f'<p>بيان اللوحة الكامل موجود على صفحتها في الموقع.<br><span class="ltr" style="font-size:14px">The full artist statement is on the work page.</span></p>'
                 f'<a class="btn" href="/works/{sl}/">{e(w.get("stmt_ar") or "ما وراء "+w["ar"])} · {e(w.get("stmt_en") or "Beyond "+w["en"])}</a>') if w.get('stmt') \
            else '<p class="soon">تُضاف حكاية اللوحة وبيانها قريبًا · The story of this work will be added soon.</p>'
        details = ('<div class="grid">' + ''.join(f'<img src="/img/d/{e(w["img"])}-{k+1}-s.webp" alt="{e(w["en"])} — detail {k+1}" loading="lazy">' for k in range(nd)) + '</div>') if nd \
            else '<p class="soon">تُضاف قريبًا · Coming soon.</p>'
        ex = e(w.get('note_ar') or '') if 'معرض' in (w.get('note_ar') or '') else ''
        exh = f'<p>{ex}</p>' if ex else '<p class="soon">لم تُعرض بعد في معرض · Not yet exhibited.</p>'
        page = f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>سيرة اللوحة: {e(w['ar'])} — {e(code)} | Heba Eissa</title>
<meta name="description" content="Provenance page of “{e(w['en'])}” ({e(code)}), an original painting by Heba Eissa.">
<link rel="icon" href="/favicon.png"><link rel="canonical" href="https://hebaeissa.art/a/{e(code)}/">
<meta property="og:title" content="سيرة اللوحة: {e(w['ar'])} | {e(w['en'])} — {e(code)}"><meta property="og:image" content="https://hebaeissa.art/img/og/{e(sl)}.jpg">
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700&family=Cormorant+Garamond:ital,wght@0,400;1,400&family=Jost:wght@400;500&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<div class="top"><a class="brand" href="/">HEBA EISSA</a><a class="ui" href="/works/{e(sl)}/">عرض اللوحة · View the work</a></div>
<main>
<div class="kick"><span class="ui">سيرة اللوحة · Provenance</span></div>
<h1>{e(w['ar'])}</h1><p class="en">{e(w['en'])}</p>
<div class="art"><img src="/img/{e(w['img'])}.webp" alt="{e(w['en'])} — {e(w['ar'])} · Heba Eissa"></div>
<h2>بطاقة العمل<small>Work card</small></h2><table>{card}</table>
<h2>الحكاية<small>The story</small></h2>{story}
<h2>التفاصيل والملمس<small>Details</small></h2>{details}
<h2>المعارض<small>Exhibitions</small></h2>{exh}
<h2>شهادة الأصالة<small>Certificate</small></h2>
<div class="coa">رقم شهادة الأصالة التي ترافق هذا العمل — طابِقه مع الشهادة التي معك<br><span class="ltr" style="font-size:14px">Match this number with the certificate you hold</span><b>COA-{e(code)}</b></div>
</main>
<footer>هبة عيسى · Heba Eissa — <a href="/">hebaeissa.art</a></footer>
</body></html>"""
        d = os.path.join(out, code); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page); n += 1
print(n, 'provenance pages generated')
