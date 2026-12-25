/* Scoped interactions for the IT programme. */
document.addEventListener('DOMContentLoaded', () => {
  const page = document.querySelector('.it-academy-page');
  if (!page) return;
  const buttons = [...page.querySelectorAll('#course-filter-container .filter-btn')];
  const cards = [...page.querySelectorAll('#course-cards-grid .course-card')];
  const count = page.querySelector('#course-filter-count');
  if (buttons.length && cards.length) {
    page.querySelector("#course-filter-container")?.removeAttribute("hidden");
    count?.closest(".filter-status")?.removeAttribute("hidden");
  }
  buttons.forEach(button => {
    button.addEventListener('click', () => {
      const filter = button.dataset.filter;
      buttons.forEach(item => {
        item.classList.toggle('active', item === button);
        item.setAttribute('aria-pressed', String(item === button));
      });
      cards.forEach(card => { card.hidden = filter !== 'all' && card.dataset.category !== filter; });
      if (count) count.textContent = String(cards.filter(card => !card.hidden).length);
    });
  });
  const note = page.querySelector('#it-locale-note');
  function syncNotice() {
    if (note) note.hidden = (document.documentElement.lang || 'vi').toLowerCase().startsWith('vi');
  }
  syncNotice();
  window.addEventListener('languageChanged', syncNotice);
  window.addEventListener('translationsLoaded', syncNotice);
});
