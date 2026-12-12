import { readFileSync } from 'node:fs';
import vm from 'node:vm';

export class Element {
  constructor(tag, document) {
    this.tagName = tag;
    this.document = document;
    this.attributes = {};
    this.children = [];
    this.listeners = {};
    this.parentElement = null;
    this.value = '';
  }
  setAttribute(key, value) {
    this.attributes[key] = String(value);
    if (key === 'value') this.value = String(value);
  }
  getAttribute(key) { return this.attributes[key] ?? null; }
  append(...items) {
    for (const item of items.flat()) {
      const child = item instanceof Element ? item : new Element('#text', this.document);
      if (!(item instanceof Element)) child.textContent = String(item);
      child.parentElement = this;
      this.children.push(child);
    }
  }
  replaceChildren(...items) {
    for (const child of this.children) {
      if (child.contains(this.document.activeElement)) this.document.activeElement = null;
      child.parentElement = null;
    }
    this.children = [];
    this.append(...items);
  }
  contains(target) {
    return this === target || this.children.some((child) => child.contains(target));
  }
  addEventListener(event, listener) { this.listeners[event] = listener; }
  dispatch(event, extra = {}) {
    let defaultPrevented = false;
    const payload = {
      target: this,
      currentTarget: this,
      preventDefault() { defaultPrevented = true; },
      ...extra,
    };
    this.listeners[event]?.(payload);
    return { defaultPrevented };
  }
  keydown(key) { return this.dispatch('keydown', { key }); }
  focus() { this.document.activeElement = this; }
  click() { this.dispatch('click'); }
  set textContent(value) { this.children = []; this.text = String(value); }
  get textContent() { return (this.text ?? '') + this.children.map((child) => child.textContent).join(''); }
}

export function descendants(element) {
  return [element, ...element.children.flatMap(descendants)];
}

export function loadDashboard(study, hashOrOptions = '') {
  const opts = typeof hashOrOptions === 'string' ? { hash: hashOrOptions } : (hashOrOptions || {});
  const hash = opts.hash ?? '';
  const document = { activeElement: null, addEventListener() {}, removeEventListener() {} };
  const root = new Element('html', document);
  document.documentElement = root;
  document.createElement = (tag) => new Element(tag, document);
  document.createElementNS = (_, tag) => document.createElement(tag);
  document.createTextNode = (text) => {
    const node = new Element('#text', document);
    node.textContent = text;
    return node;
  };
  document.getElementById = (id) => descendants(root).find((node) => node.attributes.id === id);
  const initialNodes = [
    ['script', 'study'],
    ['div', 'status', { role: 'status', 'aria-live': 'polite' }],
    ['main', 'app', { tabindex: '-1' }],
    ['footer', 'foot'],
    ['nav', 'study-nav'],
    ['button', 'theme', { type: 'button' }],
  ];
  for (const [tag, id, attrs] of initialNodes) {
    const node = document.createElement(tag);
    node.setAttribute('id', id);
    for (const [k, v] of Object.entries(attrs || {})) node.setAttribute(k, v);
    root.append(node);
  }
  document.getElementById('study').textContent = typeof study === 'string' ? study : JSON.stringify(study);
  const location = { hash };
  const events = {};
  const window = {
    scrollY: 0, scrollTo() {}, location,
    matchMedia: (query) => ({
      matches: query.includes('reduced-motion') ? Boolean(opts.reducedMotion) : opts.colorScheme === 'light',
      addEventListener() {}, removeEventListener() {},
    }),
    addEventListener: (name, handler) => { events[name] = handler; },
    requestAnimationFrame: (handler) => { handler(); },
  };
  const history = { replaceState: (_, __, url) => { location.hash = url; } };
  const storage = new Map(Object.entries(opts.storage || {}));
  const localStorage = { getItem: (key) => storage.get(key) ?? null, setItem: (key, value) => storage.set(key, value) };
  let html = readFileSync('src/vitalshift/web/dashboard.html', 'utf8');
  for (const [token, file] of [['__RESULTS_JS__', 'results.html'], ['__EXPLORER_JS__', 'explorer.html']]) {
    if (html.includes(token)) html = html.replace(token, readFileSync(`src/vitalshift/web/${file}`, 'utf8'));
  }
  const script = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((match) => match[1]).join('\n');
  vm.runInNewContext(script, { document, window, location, history, localStorage, Node: Element, URLSearchParams, requestAnimationFrame: window.requestAnimationFrame });
  return {
    document, location, events, storage,
    all: () => descendants(root),
    button: (label) => descendants(root).find((node) => node.tagName === 'button' && node.textContent === label),
    group: (label) => descendants(root).find((node) => node.attributes['aria-label'] === label),
    byTag: (tag) => descendants(root).filter((node) => node.tagName === tag),
    triggerHashChange: (nextHash) => {
      location.hash = nextHash;
      events.hashchange?.();
    },
  };
}

export function sampleStudy() {
  const names = ['escalation', 'routine_dense', 'routine_sparse'];
  const methods = ['standard', 'randomized'];
  const interval = { mean: 0.04, low: 0.01, high: 0.07 };
  return {
    label: 'simulated', disclaimer: 'Synthetic data only.', seeds: [10, 11],
    config: { n_patients: 200, n_test_patients: 100, prediction_times: [12, 24], horizon: 6 },
    methods, roc_grid: [0, 0.5, 1],
    cells: names.flatMap((train) => names.flatMap((test) => methods.map((method) => ({
      train, test, method, auroc: { mean: 0.65, low: 0.6, high: 0.7 }, ece: interval,
      roc_tpr: [0, 0.7, 1], calibration: [{ count: 100, mean_prediction: 0.1, observed_rate: 0.12 }],
    })))),
    shift: names.flatMap((train) => methods.map((method) => ({ train, method, auroc_drop: interval, ece_rise: interval }))),
    mitigation: names.map((train) => ({ train, auroc_drop_reduction: interval, ece_rise_reduction: interval })),
    explorer: {
      sites: Object.fromEntries(names.map((name) => [name, { base_rates: [0.1, 0.2, 0.3], informativeness: 1 }])),
      rate_range: [0.05, 0.9], informativeness_range: [0, 3],
      patients: [{ latent: Array(48).fill(0.5), onset: 36 }],
    },
  };
}
