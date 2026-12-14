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