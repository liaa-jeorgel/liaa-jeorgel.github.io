function linkedSection() {
  try {
    return document.getElementById(decodeURIComponent(location.hash.slice(1)));
  } catch {
    return null;
  }
}

// Reveal technical sections when a link points inside a closed disclosure.
function revealLinkedSection() {
  const section = linkedSection();
  if (!section) return;

  let details = section.querySelector(':scope > .stage-card, :scope > .journey-card') ?? section.closest('details');
  let opened = false;
  while (details) {
    if (!details.open) {
      details.open = true;
      opened = true;
    }
    details = details.parentElement.closest('details');
  }

  if (opened) requestAnimationFrame(() => section.scrollIntoView({ block: 'start' }));
}

const allowMotion = matchMedia('(prefers-reduced-motion: no-preference)');

function initSiteHeader() {
  const header = document.querySelector('.study-header');
  if (!header) return;

  function measureHeader() {
    document.documentElement.style.setProperty('--study-header-height', `${header.offsetHeight}px`);
  }

  measureHeader();
  if ('ResizeObserver' in window) new ResizeObserver(measureHeader).observe(header);
  else window.addEventListener('resize', measureHeader, { passive: true });
  return header;
}

function initHomeNavigation(header) {
  const navigation = header?.querySelector('[data-home-navigation]');
  if (!navigation) return;
  const chapters = [...navigation.querySelectorAll('a')].map((link) => ({
    link,
    section: document.getElementById(link.hash.slice(1)),
  })).filter(({ section }) => section);
  if (!chapters.length) return;

  let active;
  let frame = 0;
  let addressTimer = 0;
  let preserveDestination = false;

  function highlightChapter(chapter) {
    if (active === chapter) return;
    active = chapter;
    for (const item of chapters) {
      if (item === chapter) item.link.setAttribute('aria-current', 'location');
      else item.link.removeAttribute('aria-current');
    }
  }

  function chapterAtReadingLine() {
    const readingLine = header.getBoundingClientRect().bottom + 24;
    return chapters.findLast(({ section }) => section.getBoundingClientRect().top <= readingLine) ?? chapters[0];
  }

  function scheduleAddressUpdate() {
    clearTimeout(addressTimer);
    addressTimer = setTimeout(() => {
      if (preserveDestination) {
        preserveDestination = false;
        return;
      }
      const { link, section } = chapterAtReadingLine();
      const readingLine = header.getBoundingClientRect().bottom + 24;
      if (section.getBoundingClientRect().bottom > readingLine && location.hash !== link.hash) {
        history.replaceState(history.state, '', link.hash);
      }
    }, 180);
  }

  function followScroll() {
    if (!frame) {
      frame = requestAnimationFrame(() => {
        frame = 0;
        highlightChapter(chapterAtReadingLine());
      });
    }
    scheduleAddressUpdate();
  }

  function highlightLinkedChapter() {
    const chapter = chapters.find(({ link }) => link.hash === location.hash);
    preserveDestination = Boolean(location.hash && !chapter);
    highlightChapter(chapter ?? chapterAtReadingLine());
    if (preserveDestination) scheduleAddressUpdate();
  }

  highlightLinkedChapter();
  window.addEventListener('hashchange', highlightLinkedChapter);
  window.addEventListener('scroll', followScroll, { passive: true });
  window.addEventListener('resize', () => highlightChapter(chapterAtReadingLine()), { passive: true });
  window.addEventListener('pageshow', () => highlightChapter(chapterAtReadingLine()));
}

function initDocumentation() {
  const docs = document.querySelector('.study-docs');
  if (!docs) return;

  const cards = docs.querySelector('.study-doc-cards');
  const topics = [...cards.querySelectorAll('button')].map((button) => ({
    button,
    panel: document.getElementById(button.getAttribute('aria-controls')),
  }));
  if (topics.some(({ panel }) => !panel)) return;

  function syncCards() {
    for (const { button, panel } of topics) {
      button.setAttribute('aria-expanded', String(panel.open));
    }
  }

  for (const { button, panel } of topics) {
    panel.setAttribute('aria-labelledby', button.id);
    // Native toggles also cover links to headings or anchors inside a topic.
    panel.addEventListener('toggle', syncCards);
    button.addEventListener('click', () => {
      const opening = !panel.open;
      for (const topic of topics) {
        topic.panel.open = opening && topic.panel === panel;
      }
      syncCards();

      if (opening) {
        const { top, height } = panel.getBoundingClientRect();
        const preview = Math.min(height, 220);
        const scrollNeeded = top + preview + 16 - innerHeight;
        if (scrollNeeded > 0) window.scrollBy({ top: scrollNeeded });
      }
    });
  }

  syncCards();
  docs.classList.add('is-enhanced');
  cards.hidden = false;
}

function initC4Stages(diagram) {
  const controls = diagram.querySelector('.study-c4-stages');
  const buttons = controls.querySelectorAll('[data-c4-select]');
  const messages = diagram.querySelectorAll('[data-c4-step]');

  function selectStage(step) {
    for (const message of messages) message.hidden = message.dataset.c4Step !== step;
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button.dataset.c4Select === step));
    }
  }

  for (const button of buttons) {
    button.addEventListener('click', () => selectStage(button.dataset.c4Select));
  }
  selectStage(buttons[0].dataset.c4Select);
  controls.hidden = false;
  diagram.querySelector('.study-c4-messages').setAttribute('aria-live', 'polite');
  return selectStage;
}

function initArchitecture() {
  const diagram = document.querySelector('.study-c4');
  if (!diagram) return;

  const views = diagram.querySelectorAll('[data-c4-view]');
  const viewControls = diagram.querySelector('.study-c4-views');
  const viewButtons = viewControls.querySelectorAll('button');
  const showStage = initC4Stages(diagram);

  function showView(id) {
    for (const view of views) view.hidden = view.id !== id;
    for (const button of viewButtons) {
      button.setAttribute('aria-pressed', String(button.getAttribute('aria-controls') === id));
    }
  }

  function revealLinkedView() {
    const target = linkedSection();
    const view = target?.closest('[data-c4-view]');
    if (!view) return;

    const message = target.closest('[data-c4-step]');
    const wasHidden = view.hidden || message?.hidden;
    if (message) showStage(message.dataset.c4Step);
    showView(view.id);
    if (wasHidden) requestAnimationFrame(() => target.scrollIntoView({ block: 'start' }));
  }

  for (const button of viewButtons) {
    button.addEventListener('click', () => showView(button.getAttribute('aria-controls')));
  }
  showView(viewButtons[0].getAttribute('aria-controls'));
  revealLinkedView();
  viewControls.hidden = false;
  window.addEventListener('hashchange', revealLinkedView);
}

function initMethodDiagram() {
  const diagram = document.getElementById('c4-metodo');
  if (!diagram) return;
  const selectStage = initC4Stages(diagram);
  const stages = [...diagram.querySelectorAll('[data-c4-select]')].map((button) => button.dataset.c4Select);

  function syncStageFromLink() {
    const id = linkedSection()?.closest('.process-list > li')?.id;
    if (stages.includes(id)) selectStage(id);
  }

  syncStageFromLink();
  window.addEventListener('hashchange', syncStageFromLink);
}

function initJourneyNavigation() {
  const journey = document.getElementById('c4-evolucao');
  if (!journey) return;
  const navigation = journey.querySelector('.study-journey-nav');
  const links = navigation.querySelectorAll('a');
  const list = journey.querySelector('.research-journey');
  const milestones = [...list.children];
  let activeMilestone;
  let scrollFrame = 0;
  let addressTimer = 0;
  let leavingJourney = false;

  function highlightMilestone(selected) {
    if (!selected || activeMilestone === selected) return;
    activeMilestone = selected;
    for (const milestone of milestones) milestone.toggleAttribute('data-current', milestone === selected);
    for (const link of links) {
      if (link.hash === `#${selected.id}`) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
  }

  function highlightLinkedMilestone(target = linkedSection()) {
    const milestone = target?.closest('.research-journey > li');
    if (milestones.includes(milestone)) highlightMilestone(milestone);
  }

  function milestoneAtReadingLine() {
    const bar = navigation.getBoundingClientRect();
    const readingLine = bar.bottom + 30;
    if (!bar.height || bar.bottom <= 0 || readingLine >= innerHeight) return;
    const listBounds = list.getBoundingClientRect();
    if (listBounds.top > readingLine || listBounds.bottom <= readingLine) return;
    return milestones.findLast((milestone) => milestone.getBoundingClientRect().top <= readingLine);
  }

  function scheduleAddressUpdate() {
    clearTimeout(addressTimer);
    addressTimer = setTimeout(() => {
      // Preserve the destination of a link that takes the scroll out of the diary.
      if (leavingJourney) {
        leavingJourney = false;
        return;
      }
      const milestone = milestoneAtReadingLine();
      if (milestone && location.hash !== `#${milestone.id}`) {
        history.replaceState(history.state, '', `#${milestone.id}`);
      }
    }, 180);
  }

  function followScroll() {
    if (!navigation.offsetHeight) return;
    if (!leavingJourney && !scrollFrame) {
      scrollFrame = requestAnimationFrame(() => {
        scrollFrame = 0;
        highlightMilestone(milestoneAtReadingLine());
      });
    }
    scheduleAddressUpdate();
  }

  function measureNavigation() {
    if (navigation.offsetHeight) {
      journey.style.setProperty('--journey-nav-height', `${navigation.offsetHeight}px`);
    }
  }

  navigation.addEventListener('click', (event) => {
    const link = event.target.closest('a');
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const milestone = milestones.find((item) => link.hash === `#${item.id}`);
    if (milestone) {
      milestone.querySelector('details').open = true;
      highlightMilestone(milestone);
    }
  });

  highlightMilestone(milestones[0]);
  highlightLinkedMilestone();
  measureNavigation();
  const initialMilestone = linkedSection();
  if (milestones.includes(initialMilestone)) {
    // Align shared links once the opened diary and both navigation bars have settled.
    window.addEventListener('load', () => requestAnimationFrame(() => {
      if (linkedSection() !== initialMilestone) return;
      measureNavigation();
      initialMilestone.scrollIntoView({ block: 'start', behavior: 'instant' });
    }), { once: true });
  }
  if ('ResizeObserver' in window) new ResizeObserver(measureNavigation).observe(navigation);
  else window.addEventListener('resize', measureNavigation, { passive: true });
  window.addEventListener('hashchange', () => {
    const target = linkedSection();
    leavingJourney = Boolean(target && !journey.contains(target) && !target.contains(journey));
    highlightLinkedMilestone(target);
    scheduleAddressUpdate();
  });
  window.addEventListener('scroll', followScroll, { passive: true });
}

function animateSectionsOnScroll() {
  if (!('IntersectionObserver' in window)) return;

  const observer = new IntersectionObserver((entries) => {
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue;
      if (allowMotion.matches) target.classList.add('study-appeared');
      observer.unobserve(target);
    }
  }, { rootMargin: '0px 0px -8% 0px' });

  const sections = document.querySelectorAll(
    '.study-path h2, .study-card, .study-doc-card, .study-watch, .study-project-status, .study-reading-section, .study-chart-card'
  );
  sections.forEach((section) => observer.observe(section));
}

function animateScrollScenes(header) {
  if (!header) return;
  const hero = document.querySelector('.study-hero');
  const photo = hero?.querySelector('.study-photo-frame');
  const visuals = document.querySelectorAll('.home-card-visual');
  const reading = [...document.querySelectorAll('.study-lead, .home-card-copy > p')]
    .filter((paragraph) => !paragraph.children.length && paragraph.textContent.trim());
  let frameRequest = 0;
  let readingPrepared = false;

  function clampProgress(value) {
    return Math.max(0, Math.min(1, value));
  }

  function prepareReading() {
    for (const paragraph of reading) {
      let wordIndex = 0;
      const content = document.createDocumentFragment();
      for (const part of paragraph.textContent.split(/(\s+)/)) {
        if (!part.trim()) {
          content.append(part);
          continue;
        }
        const word = document.createElement('span');
        word.className = 'study-reading-word';
        word.style.setProperty('--word-index', wordIndex++);
        word.textContent = part;
        content.append(word);
      }
      paragraph.style.setProperty('--word-count', wordIndex);
      paragraph.replaceChildren(content);
    }
    readingPrepared = true;
  }

  function updateScenes() {
    frameRequest = 0;
    const viewport = innerHeight;
    const headerBottom = header.getBoundingClientRect().bottom;
    const scrollRange = document.documentElement.scrollHeight - viewport;
    const pageProgress = scrollRange > 0 ? clampProgress(scrollY / scrollRange) : 0;
    const photoBounds = photo?.getBoundingClientRect();
    const visualBounds = Array.from(visuals, (visual) => visual.getBoundingClientRect());
    const readingTops = reading.map((paragraph) => paragraph.getBoundingClientRect().top);

    header.style.setProperty('--scroll-progress', pageProgress.toFixed(4));

    if (photoBounds?.height) {
      const { top, height } = photoBounds;
      const travel = clampProgress((viewport - top) / Math.max(1, viewport + height - headerBottom));
      const maxShift = Math.min(32, height * .045);
      const offset = -maxShift * (2 * travel - 1);
      const rise = -20 * clampProgress((headerBottom - top) / height);
      photo.style.setProperty('--photo-shift', offset.toFixed(2) + 'px');
      photo.style.setProperty('--photo-zoom', (1.18 - travel * .075).toFixed(4));
      hero.style.setProperty('--hero-copy-shift', rise.toFixed(2) + 'px');
    }

    visuals.forEach((visual, index) => {
      const { top, height } = visualBounds[index];
      const travel = clampProgress((viewport - top) / Math.max(1, viewport + height - headerBottom));
      visual.style.setProperty('--visual-shift', ((travel - .5) * 16).toFixed(2) + 'px');
    });

    const readingStart = viewport * .91;
    const readingDistance = Math.max(55, readingStart - Math.max(headerBottom + 30, viewport * .58));
    reading.forEach((paragraph, index) => {
      const progress = clampProgress((readingStart - readingTops[index]) / readingDistance);
      paragraph.style.setProperty('--reading-progress', progress.toFixed(4));
    });
  }

  function scheduleSceneUpdate() {
    if (allowMotion.matches && !frameRequest) frameRequest = requestAnimationFrame(updateScenes);
  }

  function updateMotionPreference() {
    photo?.classList.toggle('has-parallax', allowMotion.matches);
    if (allowMotion.matches) {
      if (!readingPrepared) prepareReading();
      scheduleSceneUpdate();
    } else {
      cancelAnimationFrame(frameRequest);
      frameRequest = 0;
    }
  }

  updateMotionPreference();
  allowMotion.addEventListener('change', updateMotionPreference);
  window.addEventListener('scroll', scheduleSceneUpdate, { passive: true });
  window.addEventListener('resize', scheduleSceneUpdate, { passive: true });
  window.addEventListener('pageshow', scheduleSceneUpdate);
  const main = document.querySelector('main');
  if (main && 'ResizeObserver' in window) new ResizeObserver(scheduleSceneUpdate).observe(main);
}

const studyHeader = initSiteHeader();
revealLinkedSection();
window.addEventListener('hashchange', revealLinkedSection);
initHomeNavigation(studyHeader);
initDocumentation();
initArchitecture();
initMethodDiagram();
initJourneyNavigation();
animateSectionsOnScroll();
animateScrollScenes(studyHeader);
