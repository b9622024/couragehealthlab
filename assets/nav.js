(function () {
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  var closeButton = document.querySelector('.nav-close');
  var overlay = document.querySelector('.nav-overlay');
  if (!toggle || !nav) return;

  function isOpen() {
    return document.body.classList.contains('nav-open');
  }

  function setOpen(open, returnFocus) {
    document.body.classList.toggle('nav-open', open);
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    toggle.setAttribute('aria-label', open ? '關閉選單' : '開啟選單');
    if (open && closeButton) {
      closeButton.focus();
    } else if (!open && returnFocus) {
      toggle.focus();
    }
  }

  toggle.addEventListener('click', function () {
    setOpen(!isOpen(), false);
  });

  if (closeButton) {
    closeButton.addEventListener('click', function () {
      setOpen(false, true);
    });
  }

  if (overlay) {
    overlay.addEventListener('click', function () {
      setOpen(false, true);
    });
  }

  nav.querySelectorAll('a').forEach(function (link) {
    link.addEventListener('click', function () {
      setOpen(false, false);
    });
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && isOpen()) {
      setOpen(false, true);
    }
  });

  var desktopQuery = window.matchMedia('(min-width: 901px)');
  function handleDesktopChange(event) {
    if (event.matches && isOpen()) setOpen(false, false);
  }
  if (desktopQuery.addEventListener) {
    desktopQuery.addEventListener('change', handleDesktopChange);
  } else if (desktopQuery.addListener) {
    desktopQuery.addListener(handleDesktopChange);
  }
})();

(function () {
  var bar = document.createElement('div');
  bar.className = 'sticky-cta';
  bar.innerHTML = '<a class="sticky-cta-quiz" href="https://couragehealthlab.com/quiz">做減脂測驗</a>' +
    '<a class="sticky-cta-line" href="https://couragehealthlab.com/line">LINE 免費諮詢</a>';
  document.body.appendChild(bar);
})();
