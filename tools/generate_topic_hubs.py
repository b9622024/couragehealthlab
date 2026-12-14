#!/usr/bin/env python3
"""Maintain curated topic hub pages and reciprocal links after article sync.
No new clinical claims or automatic publication. Idempotent on an unchanged source tree."""
from pathlib import Path
from collections import defaultdict
import json,re,html,datetime
from lxml import html as lh
ROOT=Path(__file__).resolve().parents[1]; SITE=ROOT/'site'; A=SITE/'articles'
data=json.loads((ROOT/'tools/topic_hubs.json').read_text())
BASE='https://couragehealthlab.com'
stamp='2026-12-14'
esc=lambda s:html.escape(s,quote=True)
def path(h):return '/articles/'+h['slug']+'.html'
def aurl(slug):return '/articles/'+slug+'.html'
def write(f,s):f.write_text(s,encoding='utf-8')
def inject(s,key,block,anchor):
 start='<!-- CLH_TOPIC_'+key+'_START -->'; end='<!-- CLH_TOPIC_'+key+'_END -->'
 new=start+'\n'+block+'\n'+end
 if start in s:
  assert end in s
  return re.sub(re.escape(start)+r'.*?'+re.escape(end),lambda _:new,s,count=1,flags=re.S)
 assert anchor in s,(key,anchor)
 return s.replace(anchor,new+'\n'+anchor,1)
def title(slug):return lh.fromstring((A/(slug+'.html')).read_text()).xpath('string(//h1)').strip()
def hub_picker(hubs,label):
 return '<section class="related-articles" aria-label="'+esc(label)+'"><h2>'+esc(label)+'</h2><p>依照想了解的問題，選擇一條有閱讀順序的知識路徑。</p><ul>'+''.join('<li><a href="'+path(h)+'">'+esc(h['name'])+'</a><span>'+esc(h['description'])+'</span></li>' for h in hubs)+'</ul></section>'
index=(A/'index.html').read_text()
header=re.search(r'<header\b.*?</header>',index,re.S).group()
footer=re.search(r'<footer\b.*?</footer>',index,re.S).group()
back=defaultdict(list)
for h in data:
 items=[]; sections=[]
 for sec in h['sections']:
  lis=[]
  for slug,note in sec['articles']:
   t=title(slug)
   assert t,slug
   items.append({'@type':'ListItem','position':len(items)+1,'name':t,'url':BASE+aurl(slug)})
   lis.append('<li><a href="'+aurl(slug)+'">'+esc(t)+'</a><span>'+esc(note)+'</span></li>')
   if h not in back[slug]:back[slug].append(h)
  sections.append('<section class="related-articles"><h2>'+esc(sec['heading'])+'</h2><p>'+esc(sec['note'])+'</p><ul>'+''.join(lis)+'</ul></section>')
 url=BASE+path(h); name=h['title']+'｜可樂吉健康研究所'
 graph=[
 {'@context':'https://schema.org','@type':'CollectionPage','name':h['title'],'url':url,'description':h['description'],'inLanguage':'zh-Hant-TW','publisher':{'@type':'Organization','@id':BASE+'/#organization','name':'可樂吉健康研究所'},'mainEntity':{'@type':'ItemList','itemListElement':items}},
 {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'首頁','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'衛教文章','item':BASE+'/articles/'},{'@type':'ListItem','position':3,'name':h['name'],'item':url}]}]
 schemas='\n'.join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False).replace('</','<\\/')+'</script>' for x in graph)
 page=f'''<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(name)}</title><meta name="description" content="{esc(h['description'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="可樂吉健康研究所"><meta property="og:title" content="{esc(name)}"><meta property="og:description" content="{esc(h['description'])}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/assets/logo.jpg">
<link rel="icon" href="/assets/favicon.png" type="image/png"><link rel="stylesheet" href="/assets/style.css">
{schemas}
<script src="/assets/analytics.js" defer></script>
</head><body>
<a class="skip" href="#main">跳到主要內容</a>
{header}
<main id="main" class="article-wrap">
<nav aria-label="頁面路徑"><a href="/">首頁</a> ／ <a href="/articles/">衛教文章</a> ／ {esc(h['name'])}</nav>
<p class="eyebrow">知識專區 · Curated reading guide</p>
<h1>{esc(h['title'])}</h1>
<p class="meta">可樂吉健康研究所｜既有衛教文章整理</p>
<p>{esc(h['intro'])}</p>
<p><strong>建議閱讀方式：</strong>不必一次看完，先選與自己最相關的一個問題，再查閱各篇原始文章、研究限制及參考資料。</p>
{''.join(sections)}
{hub_picker([q for q in data if q!=h],'探索其他知識專區')}
<p><a href="/articles/{esc(h['category'])}.html">查看相關文章分類</a> ｜ <a href="/articles/">回到全部衛教文章</a></p>
<p class="disclaimer">本頁為衛教文章閱讀指南，不是個別健康評估或診斷。若有身體不適或醫療疑問，請諮詢合格醫療專業人員。</p>
<div class="cta-box"><h2>想整理自己的生活習慣與疑問？</h2><p>先了解可樂吉的健康陪跑服務或進行非診斷性的行動習慣測驗，再決定是否需要進一步諮詢。</p><div class="cta-row"><a class="btn btn-accent" href="/quiz">了解行動習慣測驗</a><a class="btn btn-ghost" href="/#service">了解陪跑服務</a></div></div>
</main>
{footer}
<script src="/assets/nav.js" defer></script>
</body></html>
'''
 write(A/(h['slug']+'.html'),page)
# Distinct from existing category filters; no article-card or data-category additions.
write(A/'index.html',inject(index,'INDEX',hub_picker(data,'依問題探索知識專區'),'      <!-- 文章列表工具'))
p=SITE/'index.html';write(p,inject(p.read_text(),'HOME',hub_picker(data,'健康知識專區'),'      <!-- 首頁最新文章'))
for h in data:
 p=A/(h['category']+'.html');s=p.read_text()
 write(p,inject(s,'CATEGORY',hub_picker([h],'從主題閱讀指南開始'),'      <h2>編輯精選</h2>'))
for slug,hubs in back.items():
 p=A/(slug+'.html');s=p.read_text()
 marker='<p><a href="/articles/">← 回到文章列表</a></p>'
 if marker not in s:marker='</main>'
 write(p,inject(s,'BACKLINK',hub_picker(hubs,'本篇所屬知識專區'),marker))
p=SITE/'sitemap.xml';s=p.read_text()
for u in [BASE+path(h) for h in data]+[BASE+'/learn']:
 if f'<loc>{u}</loc>' not in s:
  s=s.replace('</urlset>',f'  <url><loc>{u}</loc>'+('' if u.endswith('/learn') else f'<lastmod>{stamp}</lastmod>')+'</url>\n</urlset>')
write(p,s)
p=SITE/'llms.txt';s=p.read_text()
section='## 主題閱讀指南\n'+'\n'.join(f"- [{h['name']}]({BASE+path(h)}): {h['description']}" for h in data)+'\n- [健康內容實戰計畫](https://couragehealthlab.com/learn): 健康創作技能與經營方向的正式內容頁。\n\n'
if '## 主題閱讀指南' in s:s=re.sub(r'## 主題閱讀指南\n.*?(?=## 文章索引)',lambda _:section,s,count=1,flags=re.S)
else:s=s.replace('## 文章索引',section+'## 文章索引',1)
write(p,s)
print(json.dumps({'hubs':len(data),'linked_existing_articles':len(back),'article_hub_memberships':sum(len(v) for v in back.values()),'article_cards_existing':73,'sitemap_added_expected':4},ensure_ascii=False))
