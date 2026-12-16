// Google Analytics 4 — set GA_MEASUREMENT_ID after creating the GA4 property.
(function(){
  var GA_MEASUREMENT_ID = 'G-TFJGVKLW1F';
  window.dataLayer = window.dataLayer || [];
  function gtag(){ dataLayer.push(arguments); }
  window.gtag = gtag;
  if (/^G-[A-Z0-9]+$/.test(GA_MEASUREMENT_ID)) {
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_MEASUREMENT_ID;
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', GA_MEASUREMENT_ID);
  }
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href') || '';
    var name = null;
    if (/\/line(\?|$)|line\.me/.test(href)) name = 'click_line';
    else if (/\/quiz(\?|$)|birthday-code-fatloss/.test(href)) name = 'click_quiz';
    else if (/\/kit(\?|$)|ai-health/.test(href)) name = 'click_kit';
    else if (/\/online-coaching\.html(\?|$)/.test(href)) name = 'click_online_coaching';
    else if (/\/service\.html(\?|$)/.test(href)) name = 'click_service';
    if (name) gtag('event', name, { link_url: href, page_path: location.pathname });
  });
})();

// Meta Pixel
(function(){
  var PIXEL_ID = '30882275768084804';
  if (!window.fbq) {
    var n = window.fbq = function(){ n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
    if (!window._fbq) window._fbq = n;
    n.push = n; n.loaded = true; n.version = '2.0'; n.queue = [];
    var t = document.createElement('script');
    t.async = true;
    t.src = 'https://connect.facebook.net/en_US/fbevents.js';
    document.head.appendChild(t);
  }
  fbq('init', PIXEL_ID);
  fbq('track', 'PageView');
  // /kit 技能包頁：ViewContent
  if (/^\/kit\/?$/.test(location.pathname) || /ai-health\.html$/.test(location.pathname)) {
    fbq('track', 'ViewContent', { content_name: 'AI 健康創作技能包', content_category: 'kit' });
  }
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || !window.fbq) return;
    var href = a.getAttribute('href') || '';
    if (/\/line(\?|$)|line\.me/.test(href)) {
      fbq('track', 'Lead', { content_name: 'LINE 官方帳號', page_path: location.pathname });
    } else if (/\/quiz(\?|$)|birthday-code-fatloss/.test(href)) {
      fbq('trackCustom', 'QuizClick', { page_path: location.pathname });
    } else if (/\/kit(\?|$)|ai-health/.test(href)) {
      fbq('track', 'ViewContent', { content_name: 'AI 健康創作技能包', content_category: 'kit', page_path: location.pathname });
    }
  });
})();
// V2 conversion events: no PII (no name/birthday/weight/health data)
(function(){try{
 var p=location.pathname;
 if(/^\/articles\/.+\.html$/.test(p)&&window.gtag)gtag('event','article_view',{page_path:p});
 if(/^\/stories\//.test(p)&&window.gtag)gtag('event','story_view',{page_path:p});
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a||!window.gtag)return;var h=a.getAttribute('href')||'';
  if(/topic-/.test(h))gtag('event','topic_click',{link_url:h,page_path:p});
  if(/\/stories\//.test(h))gtag('event','story_click',{link_url:h,page_path:p});});
}catch(e){}})();

// YouTube integration: click_youtube / video_play / video_article_click (no PII)
(function(){document.addEventListener('click',function(e){
 var lite=e.target.closest&&e.target.closest('.yt-lite');
 if(lite&&!lite.dataset.loaded){lite.dataset.loaded='1';var id=lite.dataset.yt;
  if(window.gtag)gtag('event','video_play',{video_id:id,page_path:location.pathname});
  lite.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0" title="YouTube 影片播放器" allow="accelerometer;autoplay;encrypted-media;picture-in-picture" allowfullscreen loading="lazy"></iframe>';return;}
 var a=e.target.closest&&e.target.closest('a[href]');if(!a||!window.gtag)return;var h=a.getAttribute('href')||'';
 if(/youtube\.com|youtu\.be/.test(h))gtag('event','click_youtube',{link_url:h,page_path:location.pathname});
 if(a.classList.contains('video-article-link'))gtag('event','video_article_click',{link_url:h,page_path:location.pathname});
});})();
// Attribution: first-touch utm/referrer (no PII), attached to conversion clicks
(function(){try{
 var q=new URLSearchParams(location.search),k=['utm_source','utm_medium','utm_campaign','utm_content'];
 var cur={};k.forEach(function(x){if(q.get(x))cur[x]=q.get(x).slice(0,80)});
 if(Object.keys(cur).length&&!sessionStorage.getItem('attr'))sessionStorage.setItem('attr',JSON.stringify(cur));
 if(!sessionStorage.getItem('attr_ref')&&document.referrer){try{sessionStorage.setItem('attr_ref',new URL(document.referrer).hostname)}catch(e){}}
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a||!window.gtag)return;var h=a.getAttribute('href')||'';
  var name=/\/line(\?|$)|line\.me/.test(h)?'click_line_attr':/\/quiz(\?|$)|birthday-code/.test(h)?'click_quiz_attr':null;if(!name)return;
  var at={};try{at=JSON.parse(sessionStorage.getItem('attr')||'{}')}catch(e){}
  at.referrer_host=sessionStorage.getItem('attr_ref')||'direct';at.page_path=location.pathname;
  gtag('event',name,at);});
}catch(e){}})();
