(function () {
  function initSearch() {
    var overlay = document.getElementById('beautifuljekyll-search-overlay');
    if (!overlay || typeof window.SimpleJekyllSearch !== 'function') return;
    var jsonUrl = overlay.getAttribute('data-search-json') || '/assets/data/searchcorpus.json';
    window.SimpleJekyllSearch({
      searchInput: document.getElementById('nav-search-input'),
      resultsContainer: document.getElementById('search-results-container'),
      json: jsonUrl
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initSearch);
  } else {
    initSearch();
  }
})();
