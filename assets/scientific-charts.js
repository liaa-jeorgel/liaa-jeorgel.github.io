/* Visualizações interactivas construídas a partir dos CSV públicos. */
(() => {
  const root = document.querySelector('#dados');
  const data = window.luandaChartData;
  if (!root || !data?.daily.length || !data.hourly.length) return;

  const number = new Intl.NumberFormat('pt-PT', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const integer = new Intl.NumberFormat('pt-PT');
  const date = new Intl.DateTimeFormat('pt-PT', { day: '2-digit', month: 'short', year: 'numeric', timeZone: 'UTC' });
  const dayMs = 86400000;
  const clamp = (value, min, max) => Math.max(min, Math.min(max, value));
  const daily = data.daily.map(([iso, mean, min, max, observed, total, missing, temp, hum, wind]) => ({
    iso, day: Date.parse(iso) / dayMs, mean, min, max, observed, total, missing, temp, hum, wind,
  }));

  const tabList = root.querySelector('.sci-tabs');
  const tabs = [...tabList.querySelectorAll('[data-sci-tab]')];
  const panels = [...root.querySelectorAll('[data-sci-panel]')];
  let activeTab = 0;

  function positionTabIndicator() {
    const { offsetLeft, offsetTop, offsetWidth, offsetHeight } = tabs[activeTab];
    tabList.style.setProperty('--tab-x', `${offsetLeft}px`);
    tabList.style.setProperty('--tab-y', `${offsetTop}px`);
    tabList.style.setProperty('--tab-width', `${offsetWidth}px`);
    tabList.style.setProperty('--tab-height', `${offsetHeight}px`);
    tabList.classList.add('has-tab-indicator');
  }

  function activateTab(key) {
    const nextTab = tabs.findIndex((tab) => tab.dataset.sciTab === key);
    const direction = Math.sign(nextTab - activeTab);
    activeTab = nextTab;
    for (const tab of tabs) {
      const active = tab.dataset.sciTab === key;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
    }
    for (const panel of panels) {
      const visible = panel.dataset.sciPanel === key;
      if (visible && panel.hidden) panel.style.setProperty('--panel-direction', direction);
      panel.hidden = !visible;
    }
    if (!tabList.hidden) positionTabIndicator();
  }

  function activateLinkedPanel() {
    const panel = panels.find(({ id }) => `#${id}` === location.hash);
    if (!panel) return;
    activateTab(panel.dataset.sciPanel);
    requestAnimationFrame(() => panel.scrollIntoView({ block: 'nearest' }));
  }

  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => activateTab(tab.dataset.sciTab));
    tab.addEventListener('keydown', (event) => {
      const previous = (index - 1 + tabs.length) % tabs.length;
      const next = (index + 1) % tabs.length;
      const destination = { ArrowLeft: previous, ArrowRight: next, Home: 0, End: tabs.length - 1 }[event.key];
      if (destination === undefined) return;
      event.preventDefault();
      activateTab(tabs[destination].dataset.sciTab);
      tabs[destination].focus();
    });
  });

  function onChartResize(element, draw) {
    let lastWidth = element.clientWidth;
    let lastHeight = innerHeight;
    function update() {
      const width = element.clientWidth;
      if (!width || (width === lastWidth && innerHeight === lastHeight)) return;
      lastWidth = width;
      lastHeight = innerHeight;
      draw();
    }
    if ('ResizeObserver' in window) new ResizeObserver(update).observe(element);
    window.addEventListener('resize', update, { passive: true });
  }

  function updateAnimatedText(element, value) {
    if (element.textContent === value) return;
    const text = document.createElement('span');
    text.className = 'sci-value-update';
    text.textContent = value;
    element.replaceChildren(text);
  }

  function linePath(rows, x, y, value, isConsecutive = () => true) {
    let previous = null;
    let path = '';
    for (const [index, row] of rows.entries()) {
      const current = value(row);
      if (current === null) {
        previous = null;
        continue;
      }
      const point = `${x(index).toFixed(1)} ${y(current).toFixed(1)}`;
      path += previous && isConsecutive(previous, row) ? `L${point} ` : `M${point} l0 0 `;
      previous = row;
    }
    return path;
  }

  function chartGrid(width, padding, y, ticks) {
    return ticks.map((value) => `
      <line x1="${padding.l}" y1="${y(value)}" x2="${width - padding.r}" y2="${y(value)}" class="sci-gridline"/>
      <text x="${padding.l - 6}" y="${y(value) + 4}" text-anchor="end">${integer.format(value)}</text>
    `).join('');
  }

  function initTimeSeries() {
    const stage = root.querySelector('#sci-series-stage');
    const fallback = stage.querySelector('.sci-fallback');
    const year = root.querySelector('#sci-year');
    const month = root.querySelector('#sci-month');
    const met = root.querySelector('#sci-met');
    const range = root.querySelector('#sci-toggle-range');
    const gaps = root.querySelector('#sci-toggle-gaps');
    const zoomIn = root.querySelector('#sci-zoom-in');
    const zoomOut = root.querySelector('#sci-zoom-out');
    const reset = root.querySelector('#sci-zoom-reset');
    const status = root.querySelector('#sci-series-status');
    const inspector = root.querySelector('.sci-inspector');
    const inspect = root.querySelector('#sci-inspect-day');
    const dayLabel = root.querySelector('#sci-inspect-date');
    const dayMean = root.querySelector('#sci-inspect-mean');
    const dayHours = root.querySelector('#sci-inspect-hours');
    const dayRange = root.querySelector('#sci-inspect-range');
    const dayWeather = root.querySelector('#sci-inspect-weather');
    const stats = {
      mean: root.querySelector('#sci-kpi-mean'),
      max: root.querySelector('#sci-kpi-max'),
      coverage: root.querySelector('#sci-kpi-cov'),
      missing: root.querySelector('#sci-kpi-miss'),
    };
    const legend = root.querySelector('#sci-series-legend');
    const rangeKey = root.querySelector('#sci-range-key');
    const gapsKey = root.querySelector('#sci-gaps-key');
    const metKey = root.querySelector('#sci-met-key');
    const layers = {
      temp: { label: 'Temperatura', unit: '°C' },
      hum: { label: 'Humidade', unit: '%' },
      wind: { label: 'Vento', unit: 'm/s' },
    };

    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('role', 'img');
    stage.appendChild(svg);

    let filtered = daily;
    let start = 0;
    let end = filtered.length - 1;
    let selectedDay;
    let selectPoint = () => {};

    function filterPeriod() {
      const rowsInYear = year.value === 'todos' ? daily : daily.filter((row) => row.iso.startsWith(year.value));
      const monthsInYear = new Set(rowsInYear.map((row) => row.iso.slice(5, 7)));
      for (const option of month.options) {
        option.disabled = option.value !== 'todos' && !monthsInYear.has(option.value);
      }
      if (month.selectedOptions[0]?.disabled) month.value = 'todos';
      filtered = month.value === 'todos' ? rowsInYear : rowsInYear.filter((row) => row.iso.slice(5, 7) === month.value);
      start = 0;
      end = filtered.length - 1;
      drawSeries(true);
    }

    function zoom(factor) {
      const size = end - start + 1;
      const next = Math.min(filtered.length, Math.max(14, Math.round(size * factor)));
      const focus = filtered.findIndex((row) => row.day === selectedDay);
      const center = focus >= start && focus <= end ? focus : Math.round((start + end) / 2);
      start = clamp(center - Math.floor(next / 2), 0, filtered.length - next);
      end = start + next - 1;
      drawSeries(true);
    }

    function drawSeries(reveal = false) {
      const rows = filtered.slice(start, end + 1);
      if (!rows.length) return;

      const width = stage.clientWidth || 360;
      const height = Math.round(clamp(Math.min(width * .42, innerHeight * .46), 225, 360));
      const padding = { l: 40, r: met.value === 'none' ? 13 : 48, t: 22, b: 29 };
      const plotWidth = width - padding.l - padding.r;
      const bottom = height - padding.b;
      const plotHeight = bottom - padding.t;
      const first = rows[0].day;
      const last = rows.at(-1).day;
      const elapsed = last - first;
      const x = (index) => padding.l + (elapsed ? ((rows[index].day - first) / elapsed) : .5) * plotWidth;
      const showRange = range.getAttribute('aria-pressed') === 'true';
      const showGaps = gaps.getAttribute('aria-pressed') === 'true';
      const weather = met.value;
      const maxValue = Math.max(20, ...rows.map((row) => (showRange ? row.max : row.mean) ?? 0));
      const yMax = Math.ceil(maxValue / 20) * 20;
      const y = (value) => bottom - value / yMax * plotHeight;
      const consecutive = (previous, row) => row.day === previous.day + 1;
      const truncDate = new Intl.DateTimeFormat('pt-PT', {
        ...(elapsed > 300 ? { month: '2-digit', year: 'numeric' } : { day: '2-digit', month: '2-digit' }),
        timeZone: 'UTC',
      });

      function nearestIndex(fraction) {
        const wanted = first + elapsed * clamp(fraction, 0, 1);
        let left = 0;
        let right = rows.length - 1;
        while (right - left > 1) {
          const middle = Math.floor((left + right) / 2);
          if (rows[middle].day < wanted) left = middle;
          else right = middle;
        }
        return wanted - rows[left].day <= rows[right].day - wanted ? left : right;
      }

      const tickCount = Math.min(7, Math.max(2, Math.floor(plotWidth / 70)));
      const ticks = [...new Set(Array.from({ length: tickCount }, (_, i) => nearestIndex(i / (tickCount - 1))))];
      const dates = ticks.map((index, i) => {
        const anchor = ticks.length === 1 ? 'middle' : i === 0 ? 'start' : i === ticks.length - 1 ? 'end' : 'middle';
        return `<text x="${x(index)}" y="${height - 9}" text-anchor="${anchor}">${truncDate.format(rows[index].day * dayMs)}</text>`;
      }).join('');

      const observed = rows.reduce((sum, row) => sum + row.observed, 0);
      const total = rows.reduce((sum, row) => sum + row.total, 0);
      const mean = observed ? rows.reduce((sum, row) => sum + (row.mean ?? 0) * row.observed, 0) / observed : null;
      const maxHourly = Math.max(...rows.filter((row) => row.max !== null).map((row) => row.max));
      updateAnimatedText(stats.mean, mean === null ? 'Sem dados' : `${number.format(mean)} µg/m³`);
      updateAnimatedText(stats.max, Number.isFinite(maxHourly) ? `${number.format(maxHourly)} µg/m³` : 'Sem dados');
      updateAnimatedText(stats.coverage, `${number.format(100 * observed / total)}%`);
      updateAnimatedText(stats.missing, `${integer.format(total - observed)} h`);
      status.textContent = `${date.format(first * dayMs)} a ${date.format(last * dayMs)} · UTC`;

      zoomOut.disabled = start === 0 && end === filtered.length - 1;
      zoomIn.disabled = rows.length <= 14;
      reset.disabled = zoomOut.disabled && year.value === 'todos' && month.value === 'todos'
        && weather === 'none' && !showRange && showGaps;
      rangeKey.hidden = !showRange;
      gapsKey.hidden = !showGaps;
      metKey.hidden = weather === 'none';

      let bands = '';
      const bandWidth = Math.max(1.5, plotWidth / (elapsed + 1));
      if (showGaps) {
        bands = rows.map((row, i) => row.missing
          ? `<rect x="${x(i) - bandWidth / 2}" y="${padding.t}" width="${bandWidth}" height="${plotHeight}" class="sci-gap-band"/>`
          : '').join('');
      }

      let amplitude = '';
      if (showRange) {
        amplitude = rows.map((row, i) => row.min === null ? '' :
          `M${x(i).toFixed(1)} ${y(row.max).toFixed(1)} V${y(row.min).toFixed(1)} `).join('');
      }

      let weatherLine = '';
      let weatherAxis = '';
      if (weather !== 'none') {
        const values = rows.map((row) => row[weather]).filter((value) => value !== null);
        if (values.length) {
          const min = Math.floor(Math.min(...values));
          const max = Math.max(min + 1, Math.ceil(Math.max(...values)));
          const weatherY = (value) => bottom - (value - min) / (max - min) * plotHeight;
          weatherLine = linePath(rows, x, weatherY, (row) => row[weather], consecutive);
          const { unit } = layers[weather];
          weatherAxis = `<text x="${width - padding.r + 5}" y="${padding.t + 4}" class="sci-weather-label">${max} ${unit}</text>
            <text x="${width - padding.r + 5}" y="${bottom - 2}" class="sci-weather-label">${min} ${unit}</text>`;
        }
      }

      svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
      svg.setAttribute('aria-label', `Médias diárias de PM2.5, de ${date.format(first * dayMs)} a ${date.format(last * dayMs)}.`);
      svg.innerHTML = `
        <text x="${padding.l}" y="14" class="sci-axis-unit">µg/m³</text>
        ${chartGrid(width, padding, y, [0, yMax / 4, yMax / 2, 3 * yMax / 4, yMax])}
        <g class="sci-plot${reveal ? ' sci-plot-reveal' : ''}">
          ${bands}
          <path d="${amplitude}" class="sci-amplitude"/>
          <path d="${linePath(rows, x, y, (row) => row.mean, consecutive)}" class="sci-data-line"/>
          <path d="${weatherLine}" class="sci-weather-line"/>
        </g>
        ${weatherAxis}
        ${dates}
        <rect class="sci-brush" y="${padding.t}" width="0" height="${plotHeight}" visibility="hidden"/>
        <line class="sci-crosshair" y1="${padding.t}" y2="${bottom}"/>
        <circle class="sci-dot" r="4"/>
      `;

      const crosshair = svg.querySelector('.sci-crosshair');
      const dot = svg.querySelector('.sci-dot');
      const brush = svg.querySelector('.sci-brush');
      let dragStart = null;
      let dragOriginX = 0;
      let selectedIndex = -1;

      selectPoint = (index) => {
        if (index === selectedIndex) return;
        selectedIndex = index;
        const row = rows[index];
        selectedDay = row.day;
        const label = date.format(row.day * dayMs);
        const concentration = row.mean === null ? 'Sem observação' : `${number.format(row.mean)} µg/m³`;
        inspect.value = String(index);
        inspect.setAttribute('aria-valuetext', `${label}, ${concentration}`);
        dayLabel.textContent = label;
        dayMean.textContent = concentration;
        dayHours.textContent = `${row.observed} de ${row.total} h observadas${row.missing ? ` · ${row.missing} h em falta` : ''}`;
        dayRange.textContent = row.min === null ? '' : `Mín. ${number.format(row.min)} · máx. ${number.format(row.max)} µg/m³`;
        if (weather !== 'none' && row[weather] !== null) {
          const { label: name, unit } = layers[weather];
          dayWeather.textContent = `${name}: ${number.format(row[weather])} ${unit}`;
        } else {
          dayWeather.textContent = '';
        }
        const pointX = x(index);
        crosshair.setAttribute('x1', pointX);
        crosshair.setAttribute('x2', pointX);
        dot.setAttribute('cx', pointX);
        dot.setAttribute('cy', row.mean === null ? bottom : y(row.mean));
        dot.setAttribute('visibility', row.mean === null ? 'hidden' : 'visible');
      };

      inspect.max = String(rows.length - 1);
      inspect.disabled = rows.length < 2;
      const current = rows.findIndex((row) => row.day === selectedDay);
      const peak = rows.reduce((best, row, i) => (row.mean ?? -1) > (rows[best].mean ?? -1) ? i : best, 0);
      selectPoint(current < 0 ? peak : current);

      function indexAt(clientX) {
        const box = svg.getBoundingClientRect();
        return nearestIndex(((clientX - box.left) * width / box.width - padding.l) / plotWidth);
      }

      // Mouse hover and touch both update the persistent readout below the chart.
      svg.onpointerdown = (event) => {
        if (event.button !== 0) return;
        dragStart = indexAt(event.clientX);
        dragOriginX = event.clientX;
        selectPoint(dragStart);
      };
      svg.onpointermove = (event) => {
        if (event.pointerType === 'touch' && dragStart === null) return;
        const index = indexAt(event.clientX);
        selectPoint(index);
        if (dragStart !== null && rows.length > 14 && Math.abs(event.clientX - dragOriginX) >= 12) {
          brush.setAttribute('x', Math.min(x(dragStart), x(index)));
          brush.setAttribute('width', Math.abs(x(dragStart) - x(index)));
          brush.setAttribute('visibility', 'visible');
        }
      };
      function cancelDrag() {
        dragStart = null;
        brush.setAttribute('visibility', 'hidden');
      }
      svg.onpointerup = (event) => {
        if (dragStart === null) return;
        const index = indexAt(event.clientX);
        const from = Math.min(dragStart, index);
        const to = Math.max(dragStart, index);
        cancelDrag();
        if (rows.length <= 14 || to - from < 7 || Math.abs(event.clientX - dragOriginX) < 12) return;
        end = start + to;
        start += from;
        drawSeries(true);
      };
      svg.onpointercancel = cancelDrag;
      svg.onpointerleave = cancelDrag;
    }

    for (const control of [year, month]) control.addEventListener('change', filterPeriod);
    met.addEventListener('change', () => drawSeries(true));
    for (const button of [range, gaps]) {
      button.addEventListener('click', () => {
        button.setAttribute('aria-pressed', String(button.getAttribute('aria-pressed') !== 'true'));
        drawSeries(true);
      });
    }
    zoomIn.addEventListener('click', () => zoom(0.5));
    zoomOut.addEventListener('click', () => zoom(2));
    reset.addEventListener('click', () => {
      year.value = month.value = 'todos';
      met.value = 'none';
      range.setAttribute('aria-pressed', 'false');
      gaps.setAttribute('aria-pressed', 'true');
      selectedDay = undefined;
      filterPeriod();
    });
    inspect.addEventListener('input', () => selectPoint(Number(inspect.value)));

    drawSeries(true);
    fallback.hidden = true;
    inspector.hidden = false;
    legend.hidden = false;
    root.querySelector('.sci-toolbar').hidden = false;
    onChartResize(stage, drawSeries);
  }

  function initDistribution() {
    const hist = root.querySelector('#sci-histogram');
    const season = root.querySelector('#sci-season');
    const valid = daily.filter((row) => row.mean !== null);
    const bins = [
      [0, 5, '0–5'], [5, 15, '5–15'], [15, 25, '15–25'], [25, 35, '25–35'],
      [35, 50, '35–50'], [50, 100, '50–100'], [100, Infinity, '≥100'],
    ].map(([low, high, label]) => ({
      label,
      value: valid.filter(({ mean }) => mean >= low && mean < high).length,
    }));
    const months = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];
    const averages = months.map((label, index) => {
      const matching = valid.filter((row) => Number(row.iso.slice(5, 7)) === index + 1);
      const value = matching.length ? matching.reduce((total, row) => total + row.mean, 0) / matching.length : null;
      return { label, value };
    });

    function drawBars(list, values, format) {
      const max = Math.max(1, ...values.map(({ value }) => value ?? 0));
      list.innerHTML = values.map(({ label, value }, index) => `
        <li style="--bar-length:${100 * (value ?? 0) / max}%;--bar-delay:${index * 18}ms">
          <span>${label}</span><i aria-hidden="true"></i><strong>${value === null ? 'Sem dados' : format(value)}</strong>
        </li>
      `).join('');
    }

    drawBars(hist, bins, (value) => `${integer.format(value)} dias`);
    drawBars(season, averages, (value) => `${number.format(value)} µg/m³`);
  }

  function initHorizons() {
    const stage = root.querySelector('#sci-horizon-stage');
    const svg = stage.querySelector('svg');
    const buttons = root.querySelectorAll('[data-chart-horizon]');
    const origin = 24;
    const rows = data.hourly;
    const pm = ([, value]) => value;
    let selected = 1;

    function highlightTarget() {
      for (const point of svg.querySelectorAll('[data-chart-point]')) {
        point.classList.toggle('is-selected', Number(point.dataset.chartPoint) === selected);
      }
      svg.setAttribute('aria-label', `Histórico e valores observados depois da origem. Alvo destacado: +${selected} h, ${number.format(pm(rows[origin + selected]))} µg/m³.`);
    }

    function draw() {
      const width = stage.clientWidth || 360;
      const height = Math.round(clamp(width * .4, 220, 330));
      const padding = { l: 37, r: 16, t: 22, b: 29 };
      const right = width - padding.r;
      const bottom = height - padding.b;
      const yMax = Math.ceil(Math.max(20, ...rows.map(pm)) / 20) * 20;
      const x = (index) => padding.l + (right - padding.l) * index / (rows.length - 1);
      const y = (value) => bottom - value / yMax * (bottom - padding.t);
      const originX = x(origin);

      svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
      svg.innerHTML = `
        <rect x="${originX}" y="${padding.t}" width="${right - originX}" height="${bottom - padding.t}" class="sci-horizon-area"/>
        <text x="${padding.l}" y="14" class="sci-axis-unit">µg/m³</text>
        ${chartGrid(width, padding, y, [0, yMax / 4, yMax / 2, 3 * yMax / 4, yMax])}
        <line x1="${originX}" y1="${padding.t}" x2="${originX}" y2="${bottom}" class="sci-crosshair"/>
        <g class="sci-plot sci-plot-reveal">
          <path d="${linePath(rows.slice(0, origin + 1), x, y, pm)}" class="sci-weather-line sci-history-line"/>
          <path d="${linePath(rows.slice(origin), (index) => x(origin + index), y, pm)}" class="sci-data-line"/>
          <line x1="${originX}" y1="${y(pm(rows[origin]))}" x2="${x(origin + 6)}" y2="${y(pm(rows[origin]))}" class="sci-persistence-line"/>
          ${[1, 3, 6].map((h) => `<circle cx="${x(origin + h)}" cy="${y(pm(rows[origin + h]))}" r="3.5" class="sci-dot sci-horizon-point" data-chart-point="${h}"/>`).join('')}
        </g>
        <text x="${padding.l}" y="${height - 9}">t − 24 h</text>
        <text x="${originX}" y="${height - 9}" text-anchor="middle">Origem t</text>
        <text x="${right}" y="${height - 9}" text-anchor="end">t + 8 h</text>
      `;
      highlightTarget();
    }

    for (const button of buttons) {
      button.addEventListener('click', () => {
        selected = Number(button.dataset.chartHorizon);
        for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
        highlightTarget();
      });
      button.querySelector('strong').textContent = `${number.format(pm(rows[origin + Number(button.dataset.chartHorizon)]))} µg/m³`;
    }

    draw();
    onChartResize(stage, draw);
  }

  function initPreparationExample() {
    const example = root.querySelector('.study-prep-example');
    if (!example) return;
    const hours = example.querySelectorAll('[data-prep-hour]');
    const selected = example.querySelector('[data-prep-selected]');
    const explanation = example.querySelector('[data-prep-explanation]');

    for (const button of hours) {
      button.addEventListener('click', () => {
        const hour = button.dataset.prepHour;
        for (const item of hours) item.setAttribute('aria-pressed', String(item === button));
        updateAnimatedText(selected, `${hour} em UTC`);
        updateAnimatedText(explanation, button.hasAttribute('data-prep-gap')
          ? `Não havia registo às ${hour}. A grade inclui essa hora e assinala-a como ausente.`
          : `O ficheiro já tinha um registo de PM2.5 às ${hour}. A grade conserva o valor nessa posição.`);
      });
    }
  }

  initTimeSeries();
  initDistribution();
  initHorizons();
  initPreparationExample();
  activateTab('series');
  tabList.hidden = false;
  positionTabIndicator();
  if ('ResizeObserver' in window) new ResizeObserver(positionTabIndicator).observe(tabList);
  else window.addEventListener('resize', positionTabIndicator, { passive: true });
  activateLinkedPanel();
  window.addEventListener('hashchange', activateLinkedPanel);
})();
