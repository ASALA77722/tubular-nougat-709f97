document.addEventListener('DOMContentLoaded', function () {
  var menu = document.querySelector('.menu-toggle');
  var mobileNav = document.getElementById('mobile-nav');

  if (menu && mobileNav) {
    menu.addEventListener('click', function () {
      var isOpen = menu.getAttribute('aria-expanded') === 'true';
      menu.setAttribute('aria-expanded', String(!isOpen));
      menu.setAttribute('aria-label', isOpen ? 'Ouvrir le menu' : 'Fermer le menu');
      mobileNav.hidden = isOpen;
    });

    mobileNav.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        mobileNav.hidden = true;
        menu.setAttribute('aria-expanded', 'false');
        menu.setAttribute('aria-label', 'Ouvrir le menu');
      });
    });
  }

  var search = document.getElementById('guide-search');
  var guideGrid = document.getElementById('guide-grid');
  if (!search || !guideGrid) return;

  var cards = Array.from(guideGrid.querySelectorAll('.guide-card'));
  var status = document.getElementById('results-status');
  var emptyState = document.getElementById('empty-state');
  var filterButtons = Array.from(document.querySelectorAll('.guide-filter'));
  var activeCategory = 'tout';

  function normalize(value) {
    return String(value || '')
      .toLocaleLowerCase('fr-FR')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '');
  }

  function wordsFromQuery() {
    return normalize(search.value.trim())
      .split(/\s+/)
      .filter(Boolean)
      .map(function (word) { return word.length > 3 ? word.replace(/s$/, '') : word; });
  }

  function updateAddress() {
    try {
      var url = new URL(window.location.href);
      var query = search.value.trim();
      if (query) url.searchParams.set('q', query);
      else url.searchParams.delete('q');
      if (activeCategory !== 'tout') url.searchParams.set('cat', activeCategory);
      else url.searchParams.delete('cat');
      window.history.replaceState(null, '', url.pathname + url.search + url.hash);
    } catch (error) {
      // The guide filter remains usable if URL history is unavailable.
    }
  }

  function update(scrollToResults) {
    var words = wordsFromQuery();
    var visible = 0;

    cards.forEach(function (card) {
      var categories = (card.getAttribute('data-category') || '').split(/\s+/).filter(Boolean);
      var text = normalize((card.getAttribute('data-search') || '') + ' ' + card.textContent);
      var categoryMatches = activeCategory === 'tout' || categories.indexOf(activeCategory) !== -1;
      var queryMatches = words.every(function (word) { return text.indexOf(word) !== -1; });
      card.hidden = !(categoryMatches && queryMatches);
      if (!card.hidden) visible += 1;
    });

    if (emptyState) emptyState.hidden = visible !== 0;
    if (status) {
      status.textContent = words.length || activeCategory !== 'tout'
        ? visible + ' guide' + (visible === 1 ? '' : 's') + ' affiché' + (visible === 1 ? '' : 's') + '.'
        : visible + ' guides à découvrir.';
    }

    if (scrollToResults) {
      guideGrid.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  function setCategory(category, scroll) {
    activeCategory = category || 'tout';
    filterButtons.forEach(function (button) {
      var selected = button.getAttribute('data-filter') === activeCategory;
      button.classList.toggle('is-active', selected);
      button.setAttribute('aria-pressed', String(selected));
    });
    update(false);
    updateAddress();
    if (scroll) guideGrid.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  var params = new URLSearchParams(window.location.search);
  var initialQuery = params.get('q');
  var initialCategory = params.get('cat');
  if (initialQuery) search.value = initialQuery;
  if (initialCategory && filterButtons.some(function (button) { return button.getAttribute('data-filter') === initialCategory; })) {
    activeCategory = initialCategory;
  }

  search.addEventListener('input', function () {
    update(false);
    updateAddress();
  });

  filterButtons.forEach(function (button) {
    button.addEventListener('click', function () {
      setCategory(button.getAttribute('data-filter'), true);
    });
  });

  var reset = document.getElementById('reset-search');
  if (reset) {
    reset.addEventListener('click', function () {
      search.value = '';
      setCategory('tout', false);
      update(false);
      search.focus();
    });
  }

  document.addEventListener('keydown', function (event) {
    var tag = document.activeElement && document.activeElement.tagName;
    if (event.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(tag)) {
      event.preventDefault();
      search.focus();
    }
  });

  filterButtons.forEach(function (button) {
    var selected = button.getAttribute('data-filter') === activeCategory;
    button.classList.toggle('is-active', selected);
    button.setAttribute('aria-pressed', String(selected));
  });
  update(false);
});
