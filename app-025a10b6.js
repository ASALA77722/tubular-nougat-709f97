document.addEventListener('DOMContentLoaded', function () {
  const menu = document.querySelector('.menu-toggle');
  const mobileNav = document.getElementById('mobile-nav');

  if (menu && mobileNav) {
    menu.addEventListener('click', function () {
      const isOpen = menu.getAttribute('aria-expanded') === 'true';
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

  const search = document.getElementById('guide-search');
  if (!search) return;

  const guides = Array.from(document.querySelectorAll('.guide-card'));
  const form = document.getElementById('main-search');
  const status = document.getElementById('results-status');
  const emptyState = document.getElementById('empty-state');

  function normalize(value) {
    return String(value || '')
      .toLocaleLowerCase('fr-FR')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '');
  }

  function queryWords() {
    return normalize(search.value.trim())
      .split(/\s+/)
      .filter(Boolean)
      .map(function (word) { return word.length > 3 ? word.replace(/s$/, '') : word; });
  }

  function update(scrollToGuides) {
    const words = queryWords();
    let visibleCount = 0;

    guides.forEach(function (card) {
      const text = normalize((card.dataset.search || '') + ' ' + card.textContent);
      const matches = words.every(function (word) { return text.includes(word); });
      card.hidden = !matches;
      if (matches) visibleCount += 1;
    });

    if (emptyState) emptyState.hidden = visibleCount !== 0;
    if (status) {
      status.textContent = words.length
        ? visibleCount + ' guide' + (visibleCount === 1 ? '' : 's') + ' trouvé' + (visibleCount === 1 ? '' : 's') + '.'
        : visibleCount + ' guides à découvrir.';
    }

    if (scrollToGuides) {
      document.getElementById('guides')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  function updateAddress() {
    try {
      const url = new URL(window.location.href);
      const value = search.value.trim();
      if (value) url.searchParams.set('q', value);
      else url.searchParams.delete('q');
      window.history.replaceState(null, '', url.pathname + url.search + url.hash);
    } catch (error) {
      // Search still works if the browser does not support URL history updates.
    }
  }

  const initialQuery = new URLSearchParams(window.location.search).get('q');
  if (initialQuery) search.value = initialQuery;

  search.addEventListener('input', function () {
    update(false);
    updateAddress();
  });

  if (form) {
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      update(true);
      updateAddress();
    });
  }

  document.querySelectorAll('[data-query]').forEach(function (button) {
    button.addEventListener('click', function () {
      search.value = button.dataset.query || '';
      update(true);
      updateAddress();
    });
  });

  const resetSearch = document.getElementById('reset-search');
  if (resetSearch) {
    resetSearch.addEventListener('click', function () {
      search.value = '';
      update(false);
      updateAddress();
      search.focus();
    });
  }

  document.addEventListener('keydown', function (event) {
    const tag = document.activeElement && document.activeElement.tagName;
    if (event.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(tag)) {
      event.preventDefault();
      search.focus();
    }
  });

  update(false);
});
