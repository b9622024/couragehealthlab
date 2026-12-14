#!/usr/bin/env python3
"""Offline QA for the generated static preview; external requests always blocked."""
import json, threading, urllib.parse, sys, os
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT/'preview-dist'),**kw)
    def log_message(self,*a):pass
    def end_headers(self):
        self.send_header('X-Robots-Tag','noindex, nofollow, noarchive')
        super().end_headers()
    def do_GET(self):
        p=urllib.parse.urlsplit(self.path).path
        if p=='/kit':self.send_response(302);self.send_header('Location','/learn');self.end_headers();return
        self.path={'/about':'/about.html','/learn':'/learn.html','/line':'/preview-action.html','/quiz':'/preview-action.html'}.get(p,self.path)
        return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}'
results=[]; external=[]
def test(name,fn):
    try: v=fn(); results.append({'test':name,'passed':True,'detail':v})
    except Exception as e:results.append({'test':name,'passed':False,'detail':str(e)})
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, **({'executable_path':os.environ['CHROMIUM_EXECUTABLE']} if os.environ.get('CHROMIUM_EXECUTABLE') else {}))
    ctx=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    ctx.route('**/*',lambda r: r.continue_() if r.request.url.startswith(origin) or r.request.url.startswith(('data:','blob:')) else (external.append(r.request.url),r.abort())[1])
    page=ctx.new_page()
    def check_home():
        rsp=page.goto(origin+'/',wait_until='networkidle');assert rsp.status==200
        assert page.locator('#qa-preview-banner').is_visible()
        assert 'noindex' in page.locator('meta[name=robots]').get_attribute('content')
        assert 'noindex' in rsp.headers.get('x-robots-tag','')
        assert page.locator('h1').first.inner_text().strip()
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 2'), 'horizontal overflow'
        return 'mobile home visible; noindex present; no horizontal overflow'
    test('mobile_home',check_home)
    def check_articles():
        page.goto(origin+'/articles/',wait_until='networkidle')
        cards=page.locator('.article-card[data-category]')
        assert cards.count()==73,cards.count()
        visible=page.locator('.article-card[data-category]:visible')
        assert visible.count()==12,visible.count()
        page.locator('[data-article-load-more]').click()
        assert visible.count()==24,visible.count()
        page.locator('[data-article-search]').fill('內臟脂肪')
        assert 0<visible.count()<73, visible.count()
        return f'73 total; 12 initially; 24 after load; search returned {visible.count()}'
    test('article_listing_and_search',check_articles)
    def check_category():
        page.locator('[data-article-search]').fill('')
        page.locator('[data-article-filter="數字判讀"]').click()
        visible=page.locator('.article-card[data-category]:visible')
        assert visible.count()>0
        assert set(visible.evaluate_all("(els)=>els.map(e=>e.dataset.category)"))=={'數字判讀'}
        return f'{visible.count()} matching cards'
    test('category_filter',check_category)
    def check_article():
        rsp=page.goto(origin+'/articles/coffee-green-tea-fat-burning.html',wait_until='networkidle');assert rsp.status==200
        assert page.locator('h1').count()==1 and page.locator('#qa-preview-banner').is_visible()
        return page.locator('h1').inner_text()
    test('article_detail',check_article)
    def check_learn():
        page.goto(origin+'/kit',wait_until='networkidle');assert page.url.endswith('/learn')
        assert page.locator('.qa-video-missing').count()==4
        assert page.locator('video[data-video="body-fat-scale"]').count()==1
        return '4 incomplete videos disabled; one complete-segment video remains available (playback not tested)'
    test('skill_kit_and_media_guard',check_learn)
    def check_conversions():
        page.goto(origin+'/',wait_until='networkidle')
        c=page.locator('a[href*="preview-action.html?target=quiz"]').first
        assert c.count()
        c.click()
        assert 'preview-action.html' in page.url
        assert '不會' in page.locator('body').inner_text()
        for route in ('/line','/quiz'):
            page.goto(origin+route,wait_until='networkidle')
            assert page.locator('h1').inner_text()=='這是隔離測試頁'
        return 'CTA and direct /line /quiz route to local QA page'
    test('safe_conversion_paths',check_conversions)
    test('analytics_no_tracking',lambda: 'no tracking request' if not any('googletagmanager' in u or 'facebook.net' in u for u in external) else (_ for _ in ()).throw(AssertionError('tracking requested')))
    browser.close()
server.shutdown()
print(json.dumps({'results':results,'external_requests_blocked':len(external),'allPassed':all(x['passed'] for x in results)},ensure_ascii=False,indent=2))
sys.exit(0 if all(x['passed'] for x in results) else 1)
