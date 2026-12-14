#!/usr/bin/env python3
"""Offline static QA. Uses lxml (run in a dev environment with lxml installed)."""
from pathlib import Path
import json, re, subprocess, sys
from lxml import html
root=Path(__file__).resolve().parents[1]; out=root/'preview-dist'
checks=[]
def run(name,predicate,detail):
 checks.append({'test':name,'passed':bool(predicate),'detail':detail})
pages=list(out.rglob('*.html')); trees=[(f,html.fromstring(f.read_text())) for f in pages]
orig=[f for f in (root/'site').rglob('*.html')]
run('all original HTML pages included',len(pages)==len(orig)+1,f'{len(orig)} original plus conversion guard')
run('all pages have noindex',all('noindex' in ''.join(t.xpath('//meta[@name="robots"]/@content')) for _,t in trees),f'{len(pages)} pages')
# conversion guard is separately labeled on its own page
run('all original QA pages labeled',all(t.xpath('//*[@id="qa-preview-banner"]') for f,t in trees if f.name!='preview-action.html'),'banner')
idx=html.fromstring((out/'articles/index.html').read_text())
cards=idx.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," article-card ") and @data-category]')
run('article listing',len(cards)==73,f'{len(cards)} cards, fully present in static HTML')
run('article controls',all(idx.xpath('//*[@'+attr+']') for attr in ('data-article-search','data-article-filter','data-article-load-more')),'search / filter / load-more controls preserved')
hubs=json.loads((root/'tools/topic_hubs.json').read_text()) if (root/'tools/topic_hubs.json').is_file() else []
run('all source HTML files present',len(orig)==84+len(hubs),str(len(orig)))
learn=html.fromstring((out/'learn.html').read_text())
run('partial video guard',len(learn.xpath('//*[@class="qa-video-missing"]'))==4 and len(learn.xpath('//video[@data-video="body-fat-scale"]'))==1,'4 disabled; one complete-segment video available (playback not verified)')
links=[x for f,t in trees for x in t.xpath('//a/@href')]
risk=[x for x in links if re.search(r'https?://(?:www\.)?couragehealthlab\.com/(?:quiz|line)(?:[/?#]|$)|https?://(?:line\.me|lin\.ee|liff\.line\.me)/|birthday-code-fatloss\.easy-skink',x,re.I)]
run('no direct live conversion links in preview HTML',not risk,f'{len(risk)} live targets')
run('QA conversion links',any('preview-action.html?target=quiz' in x for x in links) and any('preview-action.html?target=line' in x for x in links),'both local paths')
tracks=[str(f.relative_to(out)) for f in out.rglob('*') if f.is_file() and f.suffix in ('.js','.html') and re.search(r'googletagmanager\.com|connect\.facebook\.net|fbq\([\'"]init|gtag\([\'"]config',f.read_text(encoding='utf-8'))]
run('no tracking initialization present',not tracks,f'{len(tracks)} tracking scripts')
run('robots crawl disabled','Disallow: /' in (out/'robots.txt').read_text() and not (out/'sitemap.xml').exists(),'no sitemap in QA output')
v=json.loads((root/'vercel.json').read_text()); headers=v['headers'][0]['headers']
run('deployment headers',any(h['key']=='X-Robots-Tag' and 'noindex' in h['value'] for h in headers) and any('connect-src \'self\'' in h['value'] for h in headers),'noindex and same-origin connect')
# inspect every local referenced image path in output
bad=[]
from urllib.parse import urlsplit
for f,t in trees:
 for val in t.xpath('//img/@src|//video/@poster'):
  u=urlsplit(val)
  if u.scheme or u.netloc: continue
  path=(out/u.path.lstrip('/') if u.path.startswith('/') else f.parent/u.path)
  if not path.is_file():bad.append((str(f.relative_to(out)),val))
run('image paths',not bad,{'missing_unhandled_image_refs':bad})
print(json.dumps({'mode':'offline static QA','results':checks,'allPassed':all(x['passed'] for x in checks)},ensure_ascii=False,indent=2))
sys.exit(0 if all(x['passed'] for x in checks) else 1)
