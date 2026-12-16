/* Filtros de evolução (Combinado vs. Entregue) e separadores de trabalhos relacionados. */
(() => {
  // 1. Filtros na tabela de Evolução do Projecto
  const evoSection = document.querySelector('#evolucao');
  if (evoSection) {
    const filterBtns = [...evoSection.querySelectorAll('[data-evo-filter]')];
    const rows = [...evoSection.querySelectorAll('[data-evo-state]')];
    filterBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        const state = btn.dataset.evoFilter;
        filterBtns.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
        rows.forEach((row) => {
          row.hidden = state !== 'all' && row.dataset.evoState !== state;
        });
      });
    });
  }

  // 2. Separadores de Trabalhos Relacionados (Tabela A e Tabela B)
  const relSection = document.querySelector('#trabalhos-relacionados');
  if (relSection) {
    const viewBtns = [...relSection.querySelectorAll('[data-rel-view]')];
    const panelA = relSection.querySelector('#rel-panel-a');
    const panelB = relSection.querySelector('#rel-panel-b');
    if (viewBtns.length && panelA && panelB) {
      viewBtns.forEach((btn) => {
        btn.addEventListener('click', () => {
          const mode = btn.dataset.relView;
          viewBtns.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
          panelA.hidden = mode === 'b';
          panelB.hidden = mode === 'a';
        });
      });
    }
  }
})();
