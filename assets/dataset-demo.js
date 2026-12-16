/* Demonstração dinâmica da construção dos datasets multivariados (1 h, 3 h e 6 h). */
(() => {
  const section = document.querySelector('#dataset-multivariado');
  if (!section) return;

  const numFmt = new Intl.NumberFormat('pt-PT', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const intFmt = new Intl.NumberFormat('pt-PT');

  const DATASET_META = {
    '1': { label: 'Horizonte +1 h', eligible: 49124, excluded: 1780, pct: '96,50%', targetDesc: 'PM2.5 exactamente 1 hora após t' },
    '3': { label: 'Horizonte +3 h', eligible: 49068, excluded: 1836, pct: '96,39%', targetDesc: 'PM2.5 exactamente 3 horas após t' },
    '6': { label: 'Horizonte +6 h', eligible: 48984, excluded: 1920, pct: '96,23%', targetDesc: 'PM2.5 exactamente 6 horas após t' }
  };

  const FEATURES_39 = [
    ...['1h', '3h', '6h', '24h'].map((k) => ({ name: `pm25_lag_${k}`, group: 'pm', kind: 'lag' })),
    ...['3h', '6h', '24h'].map((k) => ({ name: `pm25_mean_${k}`, group: 'pm', kind: 'mean' })),
    ...['air_temperature', 'relative_humidity', 'sea_level_pressure', 'wind_speed', 'wind_direction'].flatMap((v) =>
      ['1h', '3h', '6h', '24h'].map((k) => ({ name: `meteo_${v}_lag_${k}`, group: 'met', kind: 'lag' }))
    ),
    ...['air_temperature', 'relative_humidity', 'sea_level_pressure', 'wind_speed'].flatMap((v) =>
      ['3h', '6h', '24h'].map((k) => ({ name: `meteo_${v}_mean_${k}`, group: 'met', kind: 'mean' }))
    )
  ];

  const horizonBtns = [...section.querySelectorAll('[data-ds-horizon]')];
  const originSlider = section.querySelector('#ds-origin-slider');
  const originLabel = section.querySelector('#ds-origin-label');
  const liveContainer = section.querySelector('#ds-live-cells');
  const dimEligible = section.querySelector('#ds-dim-eligible');
  const dimExcluded = section.querySelector('#ds-dim-excluded');
  const dimRate = section.querySelector('#ds-dim-rate');
  const attrGrid = section.querySelector('#ds-attr-grid');
  const attrBtns = [...section.querySelectorAll('[data-attr-filter]')];

  let horizon = 1;
  let hourly = [];

  function renderAttrList(filter) {
    if (!attrGrid) return;
    const list = FEATURES_39.filter((f) => {
      if (filter === 'all') return true;
      if (filter === 'pm' || filter === 'met') return f.group === filter;
      return f.kind === filter;
    });
    attrGrid.innerHTML = list.map((f) => `<span class="ds-attr-chip ${f.group === 'pm' ? 'is-pm' : ''}">${f.name}</span>`).join('');
  }

  attrBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      attrBtns.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      renderAttrList(btn.dataset.attrFilter);
    });
  });
  renderAttrList('all');

  function updateSimulator() {
    const meta = DATASET_META[String(horizon)];
    if (dimEligible) dimEligible.textContent = intFmt.format(meta.eligible);
    if (dimExcluded) dimExcluded.textContent = intFmt.format(meta.excluded);
    if (dimRate) dimRate.textContent = meta.pct;

    if (!hourly.length || !originSlider || !liveContainer) return;

    const maxOrigin = hourly.length - 1 - horizon;
    originSlider.min = '24';
    originSlider.max = String(maxOrigin);
    if (Number(originSlider.value) > maxOrigin) originSlider.value = String(maxOrigin);
    const idx = Math.max(24, Math.min(maxOrigin, Number(originSlider.value)));

    const originRow = hourly[idx];
    const targetRow = hourly[idx + horizon];
    if (originLabel) originLabel.textContent = `${originRow.label} (${numFmt.format(originRow.pm25)} µg/m³)`;

    const lag = (k) => hourly[idx - k].pm25;
    const mean = (n) => {
      let s = 0;
      for (let j = 1; j <= n; j++) s += hourly[idx - j].pm25;
      return s / n;
    };

    const cards = [
      { k: 'pm25_lag_1h (t−1)', v: `${numFmt.format(lag(1))} µg/m³` },
      { k: 'pm25_lag_3h (t−3)', v: `${numFmt.format(lag(3))} µg/m³` },
      { k: 'pm25_lag_6h (t−6)', v: `${numFmt.format(lag(6))} µg/m³` },
      { k: 'pm25_lag_24h (t−24)', v: `${numFmt.format(lag(24))} µg/m³` },
      { k: 'pm25_mean_3h (t−1..t−3)', v: `${numFmt.format(mean(3))} µg/m³` },
      { k: 'pm25_mean_6h (t−1..t−6)', v: `${numFmt.format(mean(6))} µg/m³` },
      { k: 'pm25_mean_24h (t−1..t−24)', v: `${numFmt.format(mean(24))} µg/m³` },
      { k: 'Barreira causal em t', v: `Valor em t (${numFmt.format(originRow.pm25)}) NÃO entra nos lags/médias` },
      { k: `Alvo histórico y(t+${horizon}h) · ${targetRow.label}`, v: `${numFmt.format(targetRow.pm25)} µg/m³ (observado histórico, não previsão)`, target: true }
    ];

    liveContainer.innerHTML = cards.map((c) => `
      <div class="ds-live-cell ${c.target ? 'is-target' : ''}">
        <span>${c.k}</span>
        <strong>${c.v}</strong>
      </div>
    `).join('');
  }

  horizonBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      horizon = Number(btn.dataset.dsHorizon);
      horizonBtns.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      updateSimulator();
    });
  });

  if (originSlider) originSlider.addEventListener('input', updateSimulator);

  fetch('assets/data/exemplo-horario.csv')
    .then((r) => { if (!r.ok) throw new Error(); return r.text(); })
    .then((csv) => {
      hourly = csv.trim().split(/\r?\n/).slice(1).map((line) => {
        const c = line.split(',');
        const ts = c[0].replace(' ', 'T');
        return {
          ts,
          label: ts.slice(0, 16).replace('T', ' ') + ' UTC',
          pm25: Number(c[1])
        };
      });
      updateSimulator();
    })
    .catch(() => {
      updateSimulator();
    });
})();
