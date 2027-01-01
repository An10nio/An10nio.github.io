
import os,re,html,glob
from datetime import date
BASE="https://an10nio.github.io"
def meta(s,prop):
 m=re.search(r'<meta[^>]+(?:property|name)=["\']'+re.escape(prop)+r'["\'][^>]+content=["\']([^"\']+)',s,re.I) or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']'+re.escape(prop)+r'["\']',s,re.I)
 return html.unescape(m.group(1)) if m else ""
items=[]
for p in glob.glob("noticias/*.html"):
 if "modelo" in os.path.basename(p): continue
 s=open(p,encoding="utf-8",errors="ignore").read()
 t=meta(s,"og:title") or (re.search(r"<title>(.*?)</title>",s,re.S|re.I).group(1).strip() if re.search(r"<title>(.*?)</title>",s,re.S|re.I) else os.path.basename(p))
 d=meta(s,"description") or meta(s,"og:description")
 img=meta(s,"og:image")
 if not img:
  m=re.search(r'<img[^>]+src=["\']([^"\']+)',s,re.I); img=m.group(1) if m else ""
 if img and not img.startswith("http"): img="noticias/"+os.path.basename(img) if "/" not in img else img
 elif img.startswith(BASE+"/"): img=img[len(BASE)+1:]
 dt=(re.search(r'"datePublished"\s*:\s*"([0-9-]+)',s).group(1) if re.search(r'"datePublished"\s*:\s*"([0-9-]+)',s) else date.today().isoformat())
 tag=meta(s,"category") or "NOTÍCIA"
 items.append((dt,os.path.getmtime(p),p.replace(os.sep,"/"),t,d,img,tag))
items.sort(reverse=True)
cards="\n".join(f'<a class="card" href="{p}"><img src="{html.escape(img,quote=True)}" alt="{html.escape(t,quote=True)}"><span class="tag">{html.escape(tag)}</span><h3>{html.escape(t)}</h3><p>{html.escape(d)}</p></a>' for dt,_,p,t,d,img,tag in items)
block="<!-- NOTICIAS:INICIO -->\n"+cards+"\n<!-- NOTICIAS:FIM -->"
idx=open("index.html",encoding="utf-8").read()
if "<!-- NOTICIAS:INICIO -->" in idx:
 idx=re.sub(r"<!-- NOTICIAS:INICIO -->.*?<!-- NOTICIAS:FIM -->",block,idx,flags=re.S)
else:
 starts=[m.start() for m in re.finditer(r'<a class="card"',idx)]; ends=[m.end() for m in re.finditer(r"</a>",idx)]
 if starts and ends: idx=idx[:starts[0]]+block+idx[max(e for e in ends if e>starts[0]):]
 else: idx=idx.replace("</body>",block+"</body>")
open("index.html","w",encoding="utf-8").write(idx)
urls=[(BASE+"/",date.today().isoformat())]+[(f"{BASE}/{p}",dt) for dt,_,p,*_ in items]
sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>" for u,d in urls)+"\n</urlset>\n"
open("sitemap.xml","w",encoding="utf-8").write(sm)
print(len(items),"noticias")
