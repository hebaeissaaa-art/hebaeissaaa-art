#!/usr/bin/env python3
"""Generate one static page per artwork: /works/<slug>/index.html (+ og image).
Run after any change to index.html or DATA:  python3 tools/gen_works.py"""
import re, json, os, html, shutil
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=open(os.path.join(R,'index.html'),encoding='utf-8').read()
D=json.loads(re.search(r'const DATA=(\[.*?\]);\n',s,re.S).group(1))
out=os.path.join(R,'works')
if os.path.isdir(out): shutil.rmtree(out)
os.makedirs(os.path.join(R,'img','og'),exist_ok=True)
def slug(w): return w.get('slug') or re.sub(r'^[a-z]+-','',w['img'])
BG=(246,242,235)
n=0
for c in D:
    for w in c['works']:
        sl=slug(w)
        # og image 1200x630, painting centred on site background, colours untouched
        src=os.path.join(R,'img',w['img']+'.webp'); im=Image.open(src); icc=im.info.get('icc_profile')
        im=im.convert('RGB'); im.thumbnail((1080,560),Image.LANCZOS)
        cv=Image.new('RGB',(1200,630),BG); cv.paste(im,((1200-im.width)//2,(630-im.height)//2))
        ogp=os.path.join(R,'img','og',sl+'.jpg'); cv.save(ogp,quality=90,**({'icc_profile':icc} if icc else {}))
        t=f"{w['en']} — {w['ar']} | Heba Eissa"
        meta=[w.get('size',''),w.get('year','')]
        price='Acquired · مقتناة' if w.get('sold') else w.get('price','')
        desc=' · '.join(x for x in meta+[price] if x)+' — Original painting by Heba Eissa · لوحة أصلية للفنانة هبة عيسى'
        url=f'https://hebaeissa.art/works/{sl}/'
        e=lambda x: html.escape(x,quote=True)
        p=s
        p=re.sub(r'<title>.*?</title>',f'<title>{e(t)}</title>',p,count=1)
        p=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{e(desc)}">',p,count=1)
        p=re.sub(r'<meta property="og:type" content="[^"]*">','<meta property="og:type" content="article">',p,count=1)
        p=re.sub(r'<meta property="og:url" content="[^"]*">',f'<meta property="og:url" content="{url}"><link rel="canonical" href="{url}">',p,count=1)
        p=re.sub(r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="{e(w["ar"]+" | "+w["en"]+" — Heba Eissa")}">',p,count=1)
        p=re.sub(r'<meta property="og:description" content="[^"]*">',f'<meta property="og:description" content="{e(desc)}">',p,count=1)
        img=f'https://hebaeissa.art/img/og/{sl}.jpg'
        p=re.sub(r'(<meta property="og:image(?::secure_url)?" content=")[^"]*(">)',lambda m:m.group(1)+img+m.group(2),p)
        p=re.sub(r'<meta property="og:image:alt" content="[^"]*">',f'<meta property="og:image:alt" content="{e(w["en"])}">',p,count=1)
        p=re.sub(r'(<meta name="twitter:image" content=")[^"]*(">)',lambda m:m.group(1)+img+m.group(2),p,count=1)
        p=p.replace('<head>',f'<head>\n<script>window.__WORK="{sl}"</script>',1)
        d=os.path.join(out,sl); os.makedirs(d,exist_ok=True)
        open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(p); n+=1
print(n,'work pages generated')
