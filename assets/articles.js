/* 文章列表：搜尋、分類篩選與分批顯示。
   卡片都保留在 HTML 裡（無 JS 時全部可見、搜尋引擎可讀），
   本檔只負責依 data-category / data-search 篩選與控制顯示數量。 */
(function () {
  'use strict';

  var PAGE_SIZE = 12;

  var grid = document.querySelector('[data-article-grid]');
  if (!grid) return;

  var cards = Array.prototype.slice.call(
    grid.querySelectorAll('.article-card[data-category]')
  );
  var searchInput = document.querySelector('[data-article-search]');
  var filterButtons = Array.prototype.slice.call(
    document.querySelectorAll('[data-article-filter]')
  );
  var countEl = document.querySelector('[data-article-count]');
  var emptyEl = document.querySelector('[data-article-empty]');
  var loadMoreBtn = document.querySelector('[data-article-load-more]');
  var loadStatusEl = document.querySelector('[data-article-load-status]');

  var activeCategory = '全部';
  var query = '';
  var visibleLimit = PAGE_SIZE;

  function normalize(text) {
    return String(text || '')
      .toLowerCase()
      .replace(/\s+/g, '');
  }

  function cardText(card) {
    return normalize(
      (card.getAttribute('data-search') || '') + ' ' + card.textContent
    );
  }

  function matches(card) {
    if (
      activeCategory !== '全部' &&
      card.getAttribute('data-category') !== activeCategory
    ) {
      return false;
    }
    if (!query) return true;
    var haystack = cardText(card);
    return query
      .split(/\s+/)
      .filter(Boolean)
      .every(function (term) {
        return haystack.indexOf(normalize(term)) !== -1;
      });
  }

  function render() {
    var matched = cards.filter(matches);
    var shown = 0;

    cards.forEach(function (card) {
      var index = matched.indexOf(card);
      var visible = index !== -1 && index < visibleLimit;
      card.hidden = !visible;
      if (visible) shown += 1;
    });

    var isFiltered = activeCategory !== '全部' || Boolean(query.trim());
    if (countEl) {
      countEl.textContent = isFiltered
        ? '找到 ' + matched.length + ' 篇文章（全部共 ' + cards.length + ' 篇）'
        : '共 ' + cards.length + ' 篇文章';
    }

    if (emptyEl) emptyEl.hidden = matched.length !== 0;

    var hasMore = matched.length > visibleLimit;
    if (loadMoreBtn) {
      loadMoreBtn.hidden = !hasMore;
      if (hasMore) {
        loadMoreBtn.textContent =
          '載入更多文章（已顯示 ' + shown + ' / ' + matched.length + ' 篇）';
      }
    }
    if (loadStatusEl) {
      loadStatusEl.hidden = hasMore || matched.length === 0;
      if (!hasMore && matched.length > 0) {
        loadStatusEl.textContent =
          matched.length <= PAGE_SIZE
            ? '已顯示全部 ' + matched.length + ' 篇文章'
            : '已全部載入，共 ' + matched.length + ' 篇文章';
      }
    }
  }

  function resetAndRender() {
    visibleLimit = PAGE_SIZE;
    render();
  }

  if (searchInput) {
    var initialQuery = new URLSearchParams(window.location.search).get('q');
    if (initialQuery) {
      searchInput.value = initialQuery;
      query = initialQuery;
    }
    searchInput.addEventListener('input', function () {
      query = searchInput.value;
      resetAndRender();
    });
  }

  filterButtons.forEach(function (button) {
    button.addEventListener('click', function () {
      activeCategory = button.getAttribute('data-article-filter') || '全部';
      filterButtons.forEach(function (other) {
        var isActive = other === button;
        other.classList.toggle('is-active', isActive);
        other.setAttribute('aria-pressed', isActive ? 'true' : 'false');
      });
      resetAndRender();
    });
  });

  if (loadMoreBtn) {
    loadMoreBtn.addEventListener('click', function () {
      visibleLimit += PAGE_SIZE;
      render();
    });
  }

  render();
})();

/* 顯示方式切換：卡片 / 列表 / 大圖 */
(function () {
  'use strict';
  var grid = document.querySelector('[data-article-grid]');
  if (!grid) return;
  var buttons = Array.prototype.slice.call(document.querySelectorAll('[data-article-view]'));
  buttons.forEach(function (button) {
    button.addEventListener('click', function () {
      var view = button.getAttribute('data-article-view');
      grid.classList.remove('view-list', 'view-large');
      if (view === 'list') grid.classList.add('view-list');
      if (view === 'large') grid.classList.add('view-large');
      buttons.forEach(function (other) {
        var isActive = other === button;
        other.classList.toggle('is-active', isActive);
        other.setAttribute('aria-pressed', isActive ? 'true' : 'false');
      });
    });
  });
})();
