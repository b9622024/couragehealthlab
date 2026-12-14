#!/usr/bin/env python3
"""Offline checks for curated hub crawlability, metadata, routes, and reciprocal links."""
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
import json,re,sys,subprocess
from lxml import html,etree
r=Path(__file__).resolve().parents[1];site=r/'site';data=json.loads((r/'tools/topic_hubs.json').read_text())
checks=[]
def check(name,cond,detail):checks.append({'test':name,'passed':bool(cond),'detail':detail})
pages={p.relative_to(site).as_posix():html.fromstring(p.read_text()) for p in site.rglob('*.html')}
urls=etree.parse(str(site/'sitemap.xml')).xpath('//*[local-name()="loc"]/text()')
prefix='https://couragehealthlab.com'
canonical={p:t.xpath('//link[@rel="canonical"]/@href') for p,t in pages.items()}
badjson=[]
for p,t in pages.items():
 for s in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:json.loads(s)
  except Exception as e:badjson.append([p,str(e)])
check('all JSON-LD parses',not badjson,badjson)
titles=[t.xpath('string(//title)') for t in pages.values()]
check('no duplicate/empty titles',all(titles) and len(titles)==len(set(titles)),len(titles))
check('all pages exactly one H1',all(len(t.xpath('//h1'))==1 for t in pages.values()),len(pages))
check('unique sitemap URLs',len(urls)==len(set(urls)),len(urls))
check('learn sitemap direct canonical',prefix+'/learn' in urls and canonical['learn.html']==[prefix+'/learn'],'published route /learn (not /kit redirect)')
check('all sitemap routes resolve to local source', all((site/({'/':'index.html','/about':'about.html','/learn':'learn.html','/articles/':'articles/index.html'}.get(urlsplit(u).path,urlsplit(u).path.lstrip('/')))).is_file() for u in urls),len(urls))
idx=pages['articles/index.html'];cards=idx.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," article-card ") and @data-category]')
check('73 existing article cards unchanged',len(cards)==73,len(cards))
memberships=0; back=set(); expected=[]
for h in data:
 p='articles/'+h['slug']+'.html'; url='/'+p; t=pages[p];hrefs=t.xpath('//a/@href')
 assert t is not None
 listed=[a[0] for sec in h['sections'] for a in sec['articles']]
 itemlist=[]
 for s in t.xpath('//script[@type="application/ld+json"]/text()'):
  ob=json.loads(s)
  if ob.get('@type')=='CollectionPage':itemlist=[x['url'] for x in ob['mainEntity']['itemListElement']]
 check(h['slug']+': visible linked reading guide + structured data',all('/articles/'+slug+'.html' in hrefs for slug in listed) and itemlist==[prefix+'/articles/'+slug+'.html' for slug in listed],len(listed))
 check(h['slug']+': discoverable metadata / sitemap / navigation', canonical[p]==[prefix+url] and prefix+url in urls and url in idx.xpath('//a/@href') and url in pages['index.html'].xpath('//a/@href') and url in pages['articles/'+h['category']+'.html'].xpath('//a/@href') and prefix+url in (site/'llms.txt').read_text(),url)
 for slug in listed:
  members=pages['articles/'+slug+'.html'].xpath('//a/@href')
  expected.append((slug,url));memberships+=1;back.add(slug)
  if url not in members:raise AssertionError('Missing article backlink: '+slug)
check('all reciprocal article backlinks',True,{'unique_articles':len(back),'memberships':memberships})
# Only marker additions allowed on article source pages; preserve source text exactly apart from boundary whitespace.
changed=[]
for slug in back:
 p='site/articles/'+slug+'.html'; old=subprocess.check_output(['git','show','recovery-baseline:'+p],cwd=r).decode()
 new=(r/p).read_text()
 normalized=re.sub(r'<!-- CLH_TOPIC_BACKLINK_START -->.*?<!-- CLH_TOPIC_BACKLINK_END -->\n','',new,flags=re.S)
 if ''.join(old.split())!=''.join(normalized.split()):changed.append(slug)
check('source article text, original medical claims and citations retained',not changed,changed)
print(json.dumps({'mode':'offline SEO / topic-link QA','checks':checks,'allPassed':all(x['passed'] for x in checks),'hubs':len(data),'linked_articles':len(back),'sitemap_urls':len(urls),'existing_legacy_issue':'ai-health.html canonical /kit redirects to /learn; retain current route/content until legacy consolidation explicitly decided'},ensure_ascii=False,indent=2))
sys.exit(0 if all(x['passed'] for x in checks) else 1)
