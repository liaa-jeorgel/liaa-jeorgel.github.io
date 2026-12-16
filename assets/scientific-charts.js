/* Visualização científica interactiva baseada nos dados reais auditados em assets/data/. */
(() => {
  const root = document.querySelector('#dados');
  if (!root) return;

  const numFmt = new Intl.NumberFormat('pt-PT', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const intFmt = new Intl.NumberFormat('pt-PT');
  const dateFmt = (iso) => new Intl.DateTimeFormat('pt-PT', { day: '2-digit', month: 'short', year: 'numeric', timeZone: 'UTC' }).format(new Date(iso + 'T12:00:00Z'));

  /* === 1. SEPARADORES DO PAINEL CIENTÍFICO === */
  const tabs = [...root.querySelectorAll('[data-sci-tab]')];
  const panels = [...root.querySelectorAll('[data-sci-panel]')];
  function activateTab(key) {
    tabs.forEach((tab) => {
      const active = tab.dataset.sciTab === key;
      tab.setAttribute('aria-selected', String(active));
    });
    panels.forEach((panel) => {
      panel.hidden = panel.dataset.sciPanel !== key;
    });
  }
  tabs.forEach((tab, idx) => {
    tab.addEventListener('click', () => activateTab(tab.dataset.sciTab));
    tab.addEventListener('keydown', (e) => {
      let next;
      if (e.key === 'ArrowRight') next = (idx + 1) % tabs.length;
      else if (e.key === 'ArrowLeft') next = (idx - 1 + tabs.length) % tabs.length;
      if (next !== undefined) {
        e.preventDefault();
        activateTab(tabs[next].dataset.sciTab);
        tabs[next].focus();
      }
    });
  });

  /* === 2. CARREGAMENTO DOS DADOS REAIS === */
  Promise.all([
    fetch('assets/data/serie-diaria.csv').then((r) => { if (!r.ok) throw new Error('CSV diário indisponível'); return r.text(); }),
    fetch('assets/data/lacunas.json').then((r) => { if (!r.ok) throw new Error('Lacunas indisponíveis'); return r.json(); }),
    fetch('assets/data/exemplo-horario.csv').then((r) => { if (!r.ok) throw new Error('Exemplo horário indisponível'); return r.text(); })
  ]).then(([dailyCsv, gapsData, hourlyCsv]) => {
    const dailyRows = dailyCsv.trim().split(/\r?\n/).slice(1).map((line, i) => {
      const c = line.split(',');
      return {
        idx: i,
        date: c[0],
        mean: c[1] === '' ? null : Number(c[1]),
        min: c[2] === '' ? null : Number(c[2]),
        max: c[3] === '' ? null : Number(c[3]),
        observed: Number(c[4]),
        grid: Number(c[5]),
        missing: Number(c[6]),
        temp: c[7] === '' ? null : Number(c[7]),
        hum: c[8] === '' ? null : Number(c[8]),
        wind: c[9] === '' ? null : Number(c[9])
      };
    });

    const hourlyRows = hourlyCsv.trim().split(/\r?\n/).slice(1).map((line) => {
      const c = line.split(',');
      return {
        ts: c[0].replace(' ', 'T'),
        pm25: c[1] === '' ? null : Number(c[1]),
        iqr: c[3] === 'True'
      };
    });

    initTimeSeries(dailyRows, gapsData);
    initDistribution(dailyRows);
    initHorizonsChart(hourlyRows);
  }).catch(() => {
    // O fallback HTML (imagens SVG estáticas e tabelas) permanece visível caso fetch falhe.
  });

  /* === 3. TAB A: SÉRIE TEMPORAL COM ZOOM, BRUSH, LACUNAS E METEOROLOGIA === */
  function initTimeSeries(allRows, gaps) {
    const stage = root.querySelector('#sci-series-stage');
    const yearSel = root.querySelector('#sci-year');
    const monthSel = root.querySelector('#sci-month');
    const metSel = root.querySelector('#sci-met');
    const btnRange = root.querySelector('#sci-toggle-range');
    const btnGaps = root.querySelector('#sci-toggle-gaps');
    const btnZoomIn = root.querySelector('#sci-zoom-in');
    const btnZoomOut = root.querySelector('#sci-zoom-out');
    const btnReset = root.querySelector('#sci-zoom-reset');
    const statusEl = root.querySelector('#sci-series-status');
    const kpiMean = root.querySelector('#sci-kpi-mean');
    const kpiMax = root.querySelector('#sci-kpi-max');
    const kpiCov = root.querySelector('#sci-kpi-cov');
    const kpiMiss = root.querySelector('#sci-kpi-miss');
    if (!stage || !yearSel) return;

    const fallback = stage.querySelector('.sci-fallback');
    if (fallback) fallback.hidden = true;

    const tooltip = document.createElement('div');
    tooltip.className = 'sci-tooltip';
    tooltip.hidden = true;
    stage.appendChild(tooltip);

    let showRange = true;
    let showGaps = true;
    let filtered = allRows;
    let winStart = 0;
    let winEnd = allRows.length - 1;

    function applyFilter() {
      const y = yearSel.value;
      const m = monthSel.value;
      filtered = allRows.filter((r) => {
        if (y !== 'todos' && !r.date.startsWith(y)) return false;
        if (m !== 'todos' && r.date.slice(5, 7) !== m) return false;
        return true;
      });
      if (!filtered.length) filtered = allRows;
      winStart = 0;
      winEnd = filtered.length - 1;
      renderSeries();
    }

    function zoomBy(factor) {
      const span = winEnd - winStart + 1;
      const nextSpan = Math.max(14, Math.min(filtered.length, Math.round(span * factor)));
      const center = Math.round((winStart + winEnd) / 2);
      winStart = Math.max(0, center - Math.floor(nextSpan / 2));
      winEnd = Math.min(filtered.length - 1, winStart + nextSpan - 1);
      if (winEnd - winStart + 1 < nextSpan) winStart = Math.max(0, winEnd - nextSpan + 1);
      renderSeries();
    }

    function renderSeries() {
      const slice = filtered.slice(winStart, winEnd + 1);
      if (!slice.length) return;

      const obsTotal = slice.reduce((a, r) => a + r.observed, 0);
      const gridTotal = slice.reduce((a, r) => a + r.grid, 0);
      const missTotal = slice.reduce((a, r) => a + r.missing, 0);
      const weightedMean = obsTotal > 0 ? slice.reduce((a, r) => a + (r.mean === null ? 0 : r.mean * r.observed), 0) / obsTotal : 0;
      const maxHourly = Math.max(...slice.filter((r) => r.max !== null).map((r) => r.max));
      const covPct = gridTotal > 0 ? (100 * obsTotal / gridTotal) : 0;

      kpiMean.textContent = `${numFmt.format(weightedMean)} µg/m³`;
      kpiMax.textContent = `${numFmt.format(maxHourly)} µg/m³`;
      kpiCov.textContent = `${numFmt.format(covPct)}%`;
      kpiMiss.textContent = `${intFmt.format(missTotal)} h`;

      btnZoomOut.disabled = winStart === 0 && winEnd === filtered.length - 1;
      btnReset.disabled = btnZoomOut.disabled && yearSel.value === 'todos' && monthSel.value === 'todos';
      btnZoomIn.disabled = slice.length <= 14;

      const W = 960;
      const H = 340;
      const pad = { l: 56, r: 54, t: 22, b: 46 };
      const plotW = W - pad.l - pad.r;
      const plotH = H - pad.t - pad.b;

      const yMaxCandidates = slice.filter((r) => r.mean !== null).map((r) => showRange && r.max !== null ? Math.min(r.max, 260) : r.mean);
      const rawMax = Math.max(40, ...yMaxCandidates);
      const yMax = Math.ceil(rawMax / 20) * 20;

      const xFor = (i) => pad.l + (slice.length === 1 ? plotW / 2 : (i / (slice.length - 1)) * plotW);
      const yFor = (val) => pad.t + plotH - (Math.min(val, yMax) / yMax) * plotH;

      // Construir segmentos contínuos (interrompidos por dias totalmente ausentes)
      let meanPath = '';
      let areaPath = '';
      let inSeg = false;
      let segUpper = [];
      let segLower = [];

      slice.forEach((r, i) => {
        const x = xFor(i);
        if (r.mean === null) {
          if (inSeg && segUpper.length > 1) {
            areaPath += `M ${segUpper.join(' L ')} L ${segLower.reverse().join(' L ')} Z `;
          }
          inSeg = false;
          segUpper = [];
          segLower = [];
          return;
        }
        const y = yFor(r.mean);
        meanPath += `${inSeg ? 'L' : 'M'} ${x.toFixed(1)} ${y.toFixed(1)} `;
        if (showRange && r.max !== null && r.min !== null) {
          segUpper.push(`${x.toFixed(1)} ${yFor(Math.min(r.max, yMax)).toFixed(1)}`);
          segLower.push(`${x.toFixed(1)} ${yFor(r.min).toFixed(1)}`);
        }
        inSeg = true;
      });
      if (inSeg && segUpper.length > 1) {
        areaPath += `M ${segUpper.join(' L ')} L ${segLower.reverse().join(' L ')} Z `;
      }

      // Lacunas dentro da janela visível
      const firstDate = slice[0].date;
      const lastDate = slice[slice.length - 1].date;
      let gapRects = '';
      if (showGaps) {
        slice.forEach((r, i) => {
          if (r.missing > 0) {
            const x = xFor(i);
            const barW = Math.max(2.5, plotW / slice.length);
            const opacity = r.mean === null ? 0.42 : 0.22;
            gapRects += `<rect x="${(x - barW / 2).toFixed(1)}" y="${pad.t}" width="${barW.toFixed(1)}" height="${plotH}" fill="#596d7b" opacity="${opacity}"/>`;
          }
        });
      }

      // Sobreposição meteorológica
      const metKey = metSel.value;
      let metPath = '';
      let metAxis = '';
      if (metKey !== 'none') {
        const metVals = slice.map((r) => r[metKey]).filter((v) => v !== null);
        if (metVals.length) {
          const mMin = Math.floor(Math.min(...metVals));
          const mMax = Math.ceil(Math.max(...metVals)) || mMin + 1;
          const mSpan = Math.max(1, mMax - mMin);
          let mIn = false;
          slice.forEach((r, i) => {
            const v = r[metKey];
            if (v === null) { mIn = false; return; }
            const x = xFor(i);
            const y = pad.t + plotH - ((v - mMin) / mSpan) * plotH;
            metPath += `${mIn ? 'L' : 'M'} ${x.toFixed(1)} ${y.toFixed(1)} `;
            mIn = true;
          });
          const unit = metKey === 'temp' ? '°C' : metKey === 'hum' ? '%' : 'm/s';
          metAxis = `
            <text x="${W - pad.r + 8}" y="${pad.t + 10}" font-size="10" fill="#2d6a4f" font-family="ui-monospace, monospace">${mMax}${unit}</text>
            <text x="${W - pad.r + 8}" y="${pad.t + plotH}" font-size="10" fill="#2d6a4f" font-family="ui-monospace, monospace">${mMin}${unit}</text>
          `;
        }
      }

      // Grelha Y e eixo X
      let gridLines = '';
      for (let step = 0; step <= 4; step++) {
        const val = (yMax * step) / 4;
        const y = yFor(val);
        gridLines += `<line x1="${pad.l}" y1="${y.toFixed(1)}" x2="${W - pad.r}" y2="${y.toFixed(1)}" stroke="currentColor" stroke-opacity="0.12"/>`;
        gridLines += `<text x="${pad.l - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end" font-size="10" fill="currentColor" opacity="0.65" font-family="ui-monospace, monospace">${Math.round(val)}</text>`;
      }

      const tickCount = Math.min(6, slice.length);
      let xLabels = '';
      for (let t = 0; t < tickCount; t++) {
        const idx = tickCount === 1 ? 0 : Math.round((t / (tickCount - 1)) * (slice.length - 1));
        const x = xFor(idx);
        xLabels += `<text x="${x.toFixed(1)}" y="${H - 14}" text-anchor="middle" font-size="10" fill="currentColor" opacity="0.7" font-family="ui-monospace, monospace">${slice[idx].date}</text>`;
      }

      // Linha guia de directriz OMS 24h (15 µg/m³)
      const whoY = yMax >= 15 ? yFor(15) : null;
      const whoLine = whoY !== null
        ? `<line x1="${pad.l}" y1="${whoY.toFixed(1)}" x2="${W - pad.r}" y2="${whoY.toFixed(1)}" stroke="#b84b00" stroke-dasharray="4 4" stroke-opacity="0.45"/><text x="${pad.l + 6}" y="${(whoY - 5).toFixed(1)}" font-size="9.5" fill="#b84b00" opacity="0.8" font-family="ui-monospace, monospace">Ref. OMS 24 h: 15 µg/m³</text>`
        : '';

      const existingSvg = stage.querySelector('svg');
      if (existingSvg) existingSvg.remove();

      const svgNS = 'http://www.w3.org/2000/svg';
      const svg = document.createElementNS(svgNS, 'svg');
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.setAttribute('role', 'img');
      svg.setAttribute('aria-label', `Série temporal diária de PM2.5 entre ${firstDate} e ${lastDate}. Arraste para ampliar um intervalo.`);
      svg.innerHTML = `
        <g>${gridLines}</g>
        <g>${gapRects}</g>
        ${whoLine}
        ${areaPath ? `<path d="${areaPath}" fill="#f96501" fill-opacity="0.16"/>` : ''}
        <path d="${meanPath}" fill="none" stroke="#b84b00" stroke-width="1.8" stroke-linejoin="round"/>
        ${metPath ? `<path d="${metPath}" fill="none" stroke="#2d6a4f" stroke-width="1.4" stroke-dasharray="4 3"/>` : ''}
        ${metAxis}
        <line x1="${pad.l}" y1="${pad.t}" x2="${pad.l}" y2="${pad.t + plotH}" stroke="currentColor" stroke-opacity="0.25"/>
        <line x1="${pad.l}" y1="${pad.t + plotH}" x2="${W - pad.r}" y2="${pad.t + plotH}" stroke="currentColor" stroke-opacity="0.25"/>
        <text x="14" y="${pad.t + plotH / 2}" transform="rotate(-90 14 ${pad.t + plotH / 2})" text-anchor="middle" font-size="10" fill="currentColor" opacity="0.7" font-family="ui-monospace, monospace">PM2.5 (µg/m³)</text>
        <g>${xLabels}</g>
        <rect class="sci-brush" x="0" y="${pad.t}" width="0" height="${plotH}" fill="#f96501" fill-opacity="0.18" stroke="#b84b00" stroke-width="1" visibility="hidden"/>
        <line class="sci-crosshair" x1="0" y1="${pad.t}" x2="0" y2="${pad.t + plotH}" stroke="#b84b00" stroke-width="1" stroke-dasharray="2 2" visibility="hidden"/>
        <circle class="sci-dot" cx="0" cy="0" r="4.5" fill="#b84b00" stroke="#fffefa" stroke-width="2" visibility="hidden"/>
      `;
      stage.insertBefore(svg, tooltip);

      const crosshair = svg.querySelector('.sci-crosshair');
      const dot = svg.querySelector('.sci-dot');
      const brush = svg.querySelector('.sci-brush');

      let dragStartIdx = null;
      let dragStartX = null;

      function idxFromClientX(clientX) {
        const rect = svg.getBoundingClientRect();
        const svgX = ((clientX - rect.left) / rect.width) * W;
        const frac = Math.max(0, Math.min(1, (svgX - pad.l) / plotW));
        return Math.round(frac * (slice.length - 1));
      }

      function showReadout(idx, clientX, clientY) {
        const r = slice[idx];
        if (!r) return;
        const x = xFor(idx);
        crosshair.setAttribute('x1', x);
        crosshair.setAttribute('x2', x);
        crosshair.setAttribute('visibility', 'visible');
        if (r.mean !== null) {
          dot.setAttribute('cx', x);
          dot.setAttribute('cy', yFor(r.mean));
          dot.setAttribute('visibility', 'visible');
        } else {
          dot.setAttribute('visibility', 'hidden');
        }
        const metLine = metKey !== 'none' && r[metKey] !== null
          ? `<small>${metKey === 'temp' ? 'Temp.' : metKey === 'hum' ? 'Humidade' : 'Vento'}: ${numFmt.format(r[metKey])} ${metKey === 'temp' ? '°C' : metKey === 'hum' ? '%' : 'm/s'}</small>`
          : '';
        tooltip.innerHTML = `
          <small>${dateFmt(r.date)} · UTC</small>
          <strong>${r.mean === null ? 'Sem observação' : `${numFmt.format(r.mean)} µg/m³`}</strong>
          <small>${r.observed}/${r.grid} h observadas · ${r.missing} ausentes</small>
          ${r.max !== null ? `<small>Min ${numFmt.format(r.min)} · Máx ${numFmt.format(r.max)} µg/m³</small>` : ''}
          ${metLine}
        `;
        tooltip.hidden = false;
        const box = stage.getBoundingClientRect();
        const tx = Math.max(8, Math.min(box.width - tooltip.offsetWidth - 8, clientX - box.left + 14));
        const ty = Math.max(8, Math.min(box.height - tooltip.offsetHeight - 8, clientY - box.top - tooltip.offsetHeight - 10));
        tooltip.style.left = `${tx}px`;
        tooltip.style.top = `${ty}px`;
      }

      svg.addEventListener('pointerdown', (e) => {
        if (e.button !== 0 || slice.length <= 14) return;
        dragStartIdx = idxFromClientX(e.clientX);
        dragStartX = xFor(dragStartIdx);
      });
      svg.addEventListener('pointermove', (e) => {
        const idx = idxFromClientX(e.clientX);
        showReadout(idx, e.clientX, e.clientY);
        if (dragStartIdx !== null) {
          const curX = xFor(idx);
          const bx = Math.min(dragStartX, curX);
          const bw = Math.abs(curX - dragStartX);
          if (bw > 6) {
            brush.setAttribute('x', bx);
            brush.setAttribute('width', bw);
            brush.setAttribute('visibility', 'visible');
          }
        }
      });
      svg.addEventListener('pointerup', (e) => {
        if (dragStartIdx === null) return;
        const endIdx = idxFromClientX(e.clientX);
        brush.setAttribute('visibility', 'hidden');
        if (Math.abs(endIdx - dragStartIdx) >= 7) {
          const a = Math.min(dragStartIdx, endIdx);
          const b = Math.max(dragStartIdx, endIdx);
          winStart = winStart + a;
          winEnd = winStart + (b - a);
          dragStartIdx = null;
          renderSeries();
          return;
        }
        dragStartIdx = null;
      });
      svg.addEventListener('pointerleave', () => {
        dragStartIdx = null;
        brush.setAttribute('visibility', 'hidden');
        crosshair.setAttribute('visibility', 'hidden');
        dot.setAttribute('visibility', 'hidden');
        tooltip.hidden = true;
      });

      const gapHits = gaps.filter((g) => g.start_utc.slice(0, 10) >= firstDate && g.start_utc.slice(0, 10) <= lastDate).length;
      statusEl.textContent = `Janela exibida: ${dateFmt(firstDate)} a ${dateFmt(lastDate)} (${slice.length} dias · ${gapHits} episódios de lacuna visíveis). Arraste no gráfico para ampliar.`;
    }

    yearSel.addEventListener('change', applyFilter);
    monthSel.addEventListener('change', applyFilter);
    metSel.addEventListener('change', renderSeries);
    btnRange.addEventListener('click', () => {
      showRange = !showRange;
      btnRange.setAttribute('aria-pressed', String(showRange));
      renderSeries();
    });
    btnGaps.addEventListener('click', () => {
      showGaps = !showGaps;
      btnGaps.setAttribute('aria-pressed', String(showGaps));
      renderSeries();
    });
    btnZoomIn.addEventListener('click', () => zoomBy(0.5));
    btnZoomOut.addEventListener('click', () => zoomBy(2));
    btnReset.addEventListener('click', () => {
      yearSel.value = 'todos';
      monthSel.value = 'todos';
      applyFilter();
    });

    renderSeries();
  }

  /* === 4. TAB B: DISTRIBUIÇÃO E SAZONALIDADE === */
  function initDistribution(allRows) {
    const histEl = root.querySelector('#sci-hist-svg');
    const seasEl = root.querySelector('#sci-season-svg');
    if (!histEl || !seasEl) return;

    const validMeans = allRows.filter((r) => r.mean !== null).map((r) => r.mean);
    const bins = [
      { label: '0–5', a: 0, b: 5, count: 0 },
      { label: '5–15', a: 5, b: 15, count: 0 },
      { label: '15–25', a: 15, b: 25, count: 0 },
      { label: '25–35', a: 25, b: 35, count: 0 },
      { label: '35–50', a: 35, b: 50, count: 0 },
      { label: '50–100', a: 50, b: 100, count: 0 },
      { label: '>100', a: 100, b: 9999, count: 0 }
    ];
    validMeans.forEach((v) => {
      const bin = bins.find((b) => v >= b.a && v < b.b);
      if (bin) bin.count++;
    });

    const maxBin = Math.max(...bins.map((b) => b.count));
    const W = 460;
    const H = 230;
    const padL = 44;
    const padB = 34;
    const plotW = W - padL - 16;
    const plotH = H - 24 - padB;
    const bw = plotW / bins.length;

    let bars = '';
    bins.forEach((b, i) => {
      const bh = (b.count / maxBin) * plotH;
      const x = padL + i * bw + 6;
      const y = 24 + plotH - bh;
      const pct = ((100 * b.count) / validMeans.length).toFixed(1).replace('.', ',');
      bars += `
        <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${(bw - 12).toFixed(1)}" height="${bh.toFixed(1)}" rx="4" fill="${b.a >= 15 ? '#b84b00' : '#4a6b53'}"/>
        <text x="${(x + (bw - 12) / 2).toFixed(1)}" y="${(y - 5).toFixed(1)}" text-anchor="middle" font-size="9.5" fill="currentColor" font-family="ui-monospace, monospace">${b.count}</text>
        <text x="${(x + (bw - 12) / 2).toFixed(1)}" y="${H - 12}" text-anchor="middle" font-size="10" fill="currentColor" font-family="ui-monospace, monospace">${b.label}</text>
        <title>${b.label} µg/m³: ${b.count} dias (${pct}%)</title>
      `;
    });
    histEl.setAttribute('viewBox', `0 0 ${W} ${H}`);
    histEl.innerHTML = `<line x1="${padL}" y1="${24 + plotH}" x2="${W - 12}" y2="${24 + plotH}" stroke="currentColor" stroke-opacity="0.25"/>${bars}`;

    // Sazonalidade mensal (Médias Jan-Dez)
    const months = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];
    const buckets = Array.from({ length: 12 }, () => []);
    allRows.forEach((r) => {
      if (r.mean === null) return;
      const mIdx = Number(r.date.slice(5, 7)) - 1;
      buckets[mIdx].push(r.mean);
    });
    const mMeans = buckets.map((arr) => arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : 0);
    const maxM = Math.max(...mMeans, 40);
    const sw = plotW / 12;
    let sBars = '';
    mMeans.forEach((val, i) => {
      const bh = (val / maxM) * plotH;
      const x = padL + i * sw + 4;
      const y = 24 + plotH - bh;
      const peak = val >= 28;
      sBars += `
        <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${(sw - 8).toFixed(1)}" height="${bh.toFixed(1)}" rx="3" fill="${peak ? '#b84b00' : '#7b8779'}"/>
        <text x="${(x + (sw - 8) / 2).toFixed(1)}" y="${(y - 5).toFixed(1)}" text-anchor="middle" font-size="9" fill="currentColor" font-family="ui-monospace, monospace">${val.toFixed(1)}</text>
        <text x="${(x + (sw - 8) / 2).toFixed(1)}" y="${H - 12}" text-anchor="middle" font-size="9.5" fill="currentColor" font-family="ui-monospace, monospace">${months[i]}</text>
      `;
    });
    seasEl.setAttribute('viewBox', `0 0 ${W} ${H}`);
    seasEl.innerHTML = `<line x1="${padL}" y1="${24 + plotH}" x2="${W - 12}" y2="${24 + plotH}" stroke="currentColor" stroke-opacity="0.25"/>${sBars}`;
  }

  /* === 5. TAB D: HORIZONTES DE PREVISÃO (1 h, 3 h, 6 h) === */
  function initHorizonsChart(rows) {
    const svg = root.querySelector('#sci-horizons-svg');
    if (!svg || !rows.length) return;

    const W = 920;
    const H = 290;
    const pad = { l: 54, r: 30, t: 32, b: 44 };
    const plotW = W - pad.l - pad.r;
    const plotH = H - pad.t - pad.b;
    const yMax = 80;

    const originIdx = 24; // 2020-12-02T12:00:00+00:00
    const xFor = (i) => pad.l + (i / (rows.length - 1)) * plotW;
    const yFor = (v) => pad.t + plotH - (v / yMax) * plotH;

    let pastPath = '';
    let futurePath = '';
    rows.forEach((r, i) => {
      const cmd = i === 0 ? 'M' : 'L';
      if (i <= originIdx) pastPath += `${cmd} ${xFor(i).toFixed(1)} ${yFor(r.pm25).toFixed(1)} `;
      if (i >= originIdx) futurePath += `${i === originIdx ? 'M' : 'L'} ${xFor(i).toFixed(1)} ${yFor(r.pm25).toFixed(1)} `;
    });

    const ox = xFor(originIdx);
    const oy = yFor(rows[originIdx].pm25);
      const targetOffsets = [
        { h: 1, dx: 0, dy: -16, anchor: 'middle' },
        { h: 3, dx: 0, dy: 22, anchor: 'middle' },
        { h: 6, dx: 0, dy: -16, anchor: 'middle' }
      ];
      let markers = '';
      targetOffsets.forEach(({ h, dx, dy, anchor }) => {
        const idx = originIdx + h;
        const r = rows[idx];
        if (!r) return;
        const tx = xFor(idx);
        const ty = yFor(r.pm25);
        markers += `
          <line x1="${ox.toFixed(1)}" y1="${oy.toFixed(1)}" x2="${tx.toFixed(1)}" y2="${ty.toFixed(1)}" stroke="#b84b00" stroke-width="1.4" stroke-dasharray="4 3" opacity="0.7"/>
          <circle cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="5" fill="#b84b00" stroke="#fffefa" stroke-width="2"/>
          <text x="${(tx + dx).toFixed(1)}" y="${(ty + dy).toFixed(1)}" text-anchor="${anchor}" font-size="11" font-weight="600" fill="#b84b00" font-family="ui-monospace, monospace">t+${h}h: ${numFmt.format(r.pm25)}</text>
        `;
      });

    // Barra de persistência esquemática (apenas ilustrativa do protocolo planeado)
    const persEnd = xFor(originIdx + 6);
    const persLine = `<line x1="${ox.toFixed(1)}" y1="${oy.toFixed(1)}" x2="${persEnd.toFixed(1)}" y2="${oy.toFixed(1)}" stroke="#596d7b" stroke-width="1.6" stroke-dasharray="6 4"/>`;

    let grid = '';
    [0, 20, 40, 60, 80].forEach((val) => {
      const y = yFor(val);
      grid += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="currentColor" stroke-opacity="0.12"/>`;
      grid += `<text x="${pad.l - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="currentColor" opacity="0.7" font-family="ui-monospace, monospace">${val}</text>`;
    });

    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.innerHTML = `
      <rect x="${pad.l}" y="${pad.t}" width="${(ox - pad.l).toFixed(1)}" height="${plotH}" fill="#2d6a4f" fill-opacity="0.06"/>
      <rect x="${ox.toFixed(1)}" y="${pad.t}" width="${(W - pad.r - ox).toFixed(1)}" height="${plotH}" fill="#f96501" fill-opacity="0.06"/>
      ${grid}
      <line x1="${ox.toFixed(1)}" y1="${pad.t}" x2="${ox.toFixed(1)}" y2="${pad.t + plotH}" stroke="#171d19" stroke-width="1.5" stroke-dasharray="3 3"/>
      <text x="${(ox - 8).toFixed(1)}" y="${pad.t + 14}" text-anchor="end" font-size="10.5" fill="#2d6a4f" font-family="ui-monospace, monospace">← Entradas estritamente anteriores (&lt; t)</text>
      <text x="${(ox + 8).toFixed(1)}" y="${pad.t + 14}" font-size="10.5" fill="#b84b00" font-family="ui-monospace, monospace">Alvos históricos (t+1, t+3, t+6) →</text>
      <path d="${pastPath}" fill="none" stroke="#2d6a4f" stroke-width="2.2"/>
      <path d="${futurePath}" fill="none" stroke="#596d7b" stroke-width="1.8" stroke-dasharray="3 3"/>
      ${persLine}
      ${markers}
      <circle cx="${ox.toFixed(1)}" cy="${oy.toFixed(1)}" r="5.5" fill="#171d19" stroke="#fffefa" stroke-width="2"/>
      <text x="${ox.toFixed(1)}" y="${H - 12}" text-anchor="middle" font-size="10" font-weight="600" fill="currentColor" font-family="ui-monospace, monospace">Origem t · 02/12/2020 12h UTC (${numFmt.format(rows[originIdx].pm25)} µg/m³)</text>
      <text x="${pad.l}" y="${H - 12}" font-size="10" fill="currentColor" opacity="0.7" font-family="ui-monospace, monospace">t−24h</text>
      <text x="${W - pad.r}" y="${H - 12}" text-anchor="end" font-size="10" fill="currentColor" opacity="0.7" font-family="ui-monospace, monospace">t+8h</text>
    `;
  }
})();
