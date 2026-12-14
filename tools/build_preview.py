#!/usr/bin/env python3
"""Build isolated QA output from the unchanged recovered site. Never build production."""
from pathlib import Path
import json, re, shutil, html
from urllib.parse import urlsplit, urlunsplit, parse_qs, quote
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'site'
out=ROOT/'preview-dist'
manifest=json.loads((ROOT/'manifest.json').read_text())
missing={r['path'] for r in manifest['files'] if not (src/r['path']).is_file()}
if out.exists(): 
    if not (out/'.preview-generated').exists(): raise RuntimeError('Refusing to replace unrelated directory')
    shutil.rmtree(out)
shutil.copytree(src,out)
(out/'.preview-generated').write_text('Generated preview only. Never deploy to official site.\n')
(out/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
# No sitemap advertising a staging crawl; original sits in site/ unchanged.
(out/'sitemap.xml').unlink(missing_ok=True)
(out/'assets/analytics.js').write_text("/* QA preview only: analytics intentionally disabled. */\nwindow.gtag = function() {};\nwindow.fbq = function() {};\n")
(out/'assets/staging-missing.svg').write_text('''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360"><rect width="640" height="360" fill="#e9eee8"/><rect x="12" y="12" width="616" height="336" rx="16" fill="none" stroke="#86988b" stroke-dasharray="8 6"/><text x="320" y="175" text-anchor="middle" font-family="sans-serif" font-size="25" fill="#354d40">預覽素材待補</text><text x="320" y="213" text-anchor="middle" font-family="sans-serif" font-size="17" fill="#354d40">正式網站原始檔未變更</text></svg>''')
official={'couragehealthlab.com','www.couragehealthlab.com'}
def convert_href(m):
    s=m.group(2)
    try:u=urlsplit(s)
    except ValueError:return m.group(0)
    if u.netloc.lower() in official:
        s=urlunsplit(('', '',u.path or '/',u.query,u.fragment))
    u=urlsplit(s)
    if u.netloc.lower() in {'line.me','lin.ee','liff.line.me'} or u.netloc.lower().startswith('birthday-code-fatloss.'):
        s='/preview-action.html?target='+('LINE' if 'line' in u.netloc.lower() else 'quiz')
    elif not u.netloc and u.path.rstrip('/') in ('/line','/quiz'):
        s='/preview-action.html?target='+u.path.strip('/')
    return 'href='+m.group(1)+s+m.group(1)
def convert_asset(m):
    s=m.group(3)
    u=urlsplit(s)
    path=u.path.lstrip('/')
    if (not u.netloc or u.netloc in official) and path in missing and path.lower().endswith(('.jpg','.jpeg','.png','.webp')):
        s='/assets/staging-missing.svg'
    return m.group(1)+'='+m.group(2)+s+m.group(2)
banner='''<div role="status" id="qa-preview-banner" style="position:relative;z-index:2147483000;background:#163e33;color:white;text-align:center;padding:10px 16px;font:600 14px/1.6 system-ui,sans-serif">可樂吉健康研究所｜隔離測試環境（非正式網站） · 停止流量追蹤及正式諮詢導流 · 部分素材待補</div>'''
disabled=[]
def convert_video(m):
    tag=m.group(0); name=re.search(r'data-video="([^"]+)"',tag); n=re.search(r'data-parts="(\d+)"',tag)
    if name and n:
        expected=[f"assets/videos/{name.group(1)}.part{i:02d}" for i in range(int(n.group(1)))]
        if any(p in missing for p in expected):
            disabled.append(name.group(1))
            return '<div class="qa-video-missing" role="status" style="padding:32px 16px;background:#e9eee8;color:#254c3b;text-align:center;border-radius:12px">影片原始片段待補 · 此測試環境暫不播放</div>'
    return tag
for f in out.rglob('*.html'):
    s=f.read_text(encoding='utf-8')
    s=re.sub(r'<meta\s+name=["\']robots["\'][^>]*>', '', s, flags=re.I)
    s=re.sub(r'</head>', '<meta name="robots" content="noindex,nofollow,noarchive"></head>',s,count=1,flags=re.I)
    s=re.sub(r'<body\b[^>]*>',lambda m:m.group(0)+banner,s,count=1,flags=re.I)
    s=re.sub(r'href=(["\'])([^"\']+)\1',convert_href,s,flags=re.I)
    s=re.sub(r'(src|poster)=(["\'])([^"\']+)\2',convert_asset,s,flags=re.I)
    s=re.sub(r'<video\b[^>]*>\s*</video>',convert_video,s,flags=re.I)
    f.write_text(s,encoding='utf-8')
# Sticky nav is inserted dynamically by production JS, replace its real conversion destinations in preview output only.
nav=out/'assets/nav.js'
t=nav.read_text()
for action in ('quiz','line'):
    t=t.replace('https://couragehealthlab.com/'+action,'/preview-action.html?target='+action)
nav.write_text(t)
(out/'preview-action.html').write_text('''<!doctype html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><title>測試轉換入口</title><style>body{font-family:system-ui;background:#f8f6ef;color:#234a3c;padding:2rem;line-height:1.7;max-width:680px;margin:auto}a{color:#234a3c}</style></head><body><h1>這是隔離測試頁</h1><p>此環境不會提交真實測驗、不會加入 LINE，也不會寫入正式流量追蹤或顧客資料。這只是確認轉換入口可以正常到達的安全測試頁。</p><p><a href="/">返回測試首頁</a></p></body></html>''')
# Output config is not needed by static browser; keep root Vercel settings authoritative.
(out/'vercel.json').unlink(missing_ok=True)
print(json.dumps({'html_files':len(list(out.rglob('*.html'))),'missing_source_paths':len(missing),'disabled_video_instances':len(disabled),'disabled_video_names':sorted(set(disabled)),'analytics_enabled':False,'production_source_untouched':True},ensure_ascii=False))
