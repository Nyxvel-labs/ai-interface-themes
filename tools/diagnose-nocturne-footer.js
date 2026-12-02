/* Paste into DevTools Console on the affected ChatGPT conversation. */
(() => {
  // CSS pixels in the page viewport. Set these inside the black strip, beside the composer.
  const x = Math.round(innerWidth * 0.25);
  const y = innerHeight - 10;
  const referenceY = y - 50;

  const footer = '[data-thread-scroll-footer]';
  const timeline = '[data-app-action-timeline-scroll]';
  const threadForm = 'form[data-composer-placement="thread"]';
  const thread = `#thread, [data-message-author-role], [data-testid^="conversation-turn-"], ${timeline} ${footer}, ${footer} ${threadForm}`;
  const shell = '[data-app-shell-main-surface="browser"]';
  const home = '[class*="home-main-content"]';
  const homeDescendants = `[class*="home-composer-layout"], ${home}`;
  const canvas = `:is([data-app-shell-active-page="true"] main${shell}, ${shell}:has(${thread}))`
    + `:not(${home}):not(:has(${homeDescendants}))`;
  const threadCanvas = `${canvas}:has(${thread})`;
  const fadeSelector = `${threadCanvas} :has(> ${footer})`;
  const candidates = new Map();

  function add(element, reason) {
    if (!element) return null;
    if (!candidates.has(element)) candidates.set(element, {id: candidates.size + 1, reasons: []});
    const entry = candidates.get(element);
    entry.reasons.push(reason);
    return entry.id;
  }

  function probe(label, pointY) {
    return {x, y: pointY, hits: document.elementsFromPoint(x, pointY).slice(0, 8).map(
      (element, index) => add(element, `${label} hit ${index + 1}`),
    )};
  }

  const probes = {strip: probe('strip', y), reference: probe('reference', referenceY)};
  const footerElements = [...document.querySelectorAll(footer)];
  footerElements.slice(0, 4).forEach((element, index) => {
    const backplates = element.querySelectorAll('div.bg-surface:not(:is(form *, [data-composer-body] *))');
    [...backplates].slice(0, 6).forEach(layer => add(layer, `footer ${index + 1}, surface descendant`));
    let depth = 0;
    for (let node = element; node; node = node.parentElement, depth++) {
      add(node, `footer ${index + 1}, ancestor depth ${depth}`);
      if (depth < 4) {
        add(node.previousElementSibling, `footer ${index + 1}, depth ${depth}, previous sibling`);
        add(node.nextElementSibling, `footer ${index + 1}, depth ${depth}, next sibling`);
      }
      if (node === document.body) break;
    }
  });

  function withoutUrls(value) {
    return value.replace(/url\(\s*(?:"[^"]*"|'[^']*'|[^)]*)\)/gi, 'url(…)')
      .replace(/"[^"]*"|'[^']*'/g, '…').slice(0, 240);
  }

  function paint(element, pseudo) {
    const style = getComputedStyle(element, pseudo);
    if (pseudo && (style.content === 'none' || style.content === 'normal' || style.display === 'none')) {
      return null;
    }
    const fields = {};
    const defaults = {
      backgroundColor: 'rgba(0, 0, 0, 0)', backgroundImage: 'none', boxShadow: 'none',
      maskImage: 'none', position: 'static', zIndex: 'auto', opacity: '1', visibility: 'visible',
      pointerEvents: 'auto', overflow: 'visible', isolation: 'auto', transform: 'none',
    };
    for (const [property, defaultValue] of Object.entries(defaults)) {
      const value = style[property];
      if (value && value !== defaultValue) fields[property] = withoutUrls(value);
    }
    const surface = style.getPropertyValue('--color-surface').trim();
    if (surface) fields.surface = withoutUrls(surface);
    if (pseudo) {
      fields.size = [style.width, style.height];
      const radius = style.getPropertyValue('--composer-radius').trim();
      if (radius) fields.composerRadius = withoutUrls(radius);
    }
    if (style.position !== 'static') fields.inset = [style.top, style.right, style.bottom, style.left];
    return fields;
  }

  const rows = [...candidates].map(([element, entry]) => {
    const box = element.getBoundingClientRect();
    return {
      ...entry,
      parent: candidates.get(element.parentElement)?.id ?? null,
      tag: element.localName,
      idHint: ['thread', 'thread-bottom', 'thread-bottom-container', 'prompt-textarea'].includes(element.id)
        ? element.id : null,
      hooks: ['data-thread-scroll-footer', 'data-composer-body', 'data-app-shell-main-surface',
        'data-app-shell-active-page', 'data-app-shell-main-content-layout', 'data-app-action-timeline-scroll',
        'data-composer-placement'].filter(name => element.hasAttribute(name)),
      rect: [box.x, box.y, box.width, box.height].map(Math.round),
      paddingBottom: getComputedStyle(element).paddingBottom,
      matchesCanvas: element.matches(canvas),
      matchesThreadCanvas: element.matches(threadCanvas),
      matchesFadeOwner: element.matches(fadeSelector),
      element: paint(element),
      before: paint(element, '::before'),
      after: paint(element, '::after'),
    };
  });

  return JSON.stringify({
    viewport: [innerWidth, innerHeight],
    themeMediaMatches: matchMedia('screen and (forced-colors: none)').matches,
    themeNightToken: withoutUrls(getComputedStyle(document.documentElement).getPropertyValue('--nx-night').trim()),
    footerCount: footerElements.length,
    selectors: {
      canvas: document.querySelectorAll(canvas).length,
      threadCanvas: document.querySelectorAll(threadCanvas).length,
      fadeOwner: document.querySelectorAll(fadeSelector).length,
      shells: [...document.querySelectorAll(shell)].slice(0, 4).map(element => ({
        row: candidates.get(element)?.id ?? null,
        tag: element.localName,
        hasThreadMarker: Boolean(element.querySelector(thread)),
        hasHomeMarker: element.matches(home) || Boolean(element.querySelector(homeDescendants)),
        containsFooter: Boolean(element.querySelector(footer)),
      })),
    },
    probes,
    rows,
  });
})();
