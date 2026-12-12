import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { descendants, loadDashboard, sampleStudy } from './dashboard-harness.mjs';

test('sliders keep the same focused control across consecutive input events', () => {
  const page = loadDashboard(sampleStudy());
  const input = page.document.getElementById('rate0');
  input.focus();
  for (const value of ['0.21', '0.22', '0.23']) {
    input.value = value;
    input.dispatch('input');
    assert.ok(page.document.getElementById('rate0') === input, 'slider node was replaced');
    assert.ok(page.document.activeElement === input, 'slider lost focus');
  }
});

test('training-site selection retains keyboard focus after updating results', () => {
  const page = loadDashboard(sampleStudy());
  const button = page.group('Training site').children[1];
  button.focus();
  button.click();
  assert.equal(page.document.activeElement?.textContent, button.textContent);
  assert.equal(page.document.activeElement?.getAttribute('aria-pressed'), 'true');
});

test('shared URL restores the selected training site and metric', () => {
  const page = loadDashboard(sampleStudy(), '#train=routine_dense&metric=ece');
  const selected = page.group('Training site').children.find((node) => node.getAttribute('aria-pressed') === 'true');
  assert.equal(selected.textContent, 'Site B: routine dense');
  assert.equal(page.button('ECE').getAttribute('aria-pressed'), 'true');
  page.button('AUROC').click();
  assert.match(page.location.hash, /metric=auroc/);
});

test('empty studies explain the next action without a load failure', () => {
  const page = loadDashboard({ label: 'simulated', cells: [] });
  assert.match(page.document.getElementById('app').textContent, /No study results yet/);
  assert.doesNotMatch(page.document.getElementById('app').textContent, /Could not load/);
});

test('invalid embedded JSON exposes an actionable error', () => {
  const page = loadDashboard('{invalid');
  assert.match(page.document.getElementById('app').textContent, /Could not load results/);
  assert.match(page.document.getElementById('app').textContent, /python -m vitalshift\.demo/);
});

test('policy draws replay exactly from the same seed and actions', () => {
  const draw = () => {
    const page = loadDashboard(sampleStudy());
    page.button('Draw a randomized-training policy').click();
    return ['rate0', 'rate1', 'rate2', 'inf'].map((id) => page.document.getElementById(id).value);
  };
  assert.deepEqual(draw(), draw());
});

test('confidence intervals are available through a keyboard disclosure', () => {
  const page = loadDashboard(sampleStudy());
  const summaries = page.byTag('summary').filter((node) => node.getAttribute('data-row') !== null);
  assert.equal(summaries.length, 9);
  for (const summary of summaries) assert.match(summary.parentElement.textContent, /95% CI/);
});

test('the study opens on the matrix in a fixed palette', () => {
  const page = loadDashboard(sampleStudy(), {
    colorScheme: 'dark',
    storage: { 'vitalshift-theme': 'dark' },
    hash: '#theme=dark&train=routine_sparse',
  });
  assert.equal(page.document.getElementById('theme'), undefined);
  assert.equal(page.document.documentElement.getAttribute('data-theme'), null);
  assert.doesNotMatch(page.location.hash, /theme=/);
  assert.match(page.location.hash, /train=routine_sparse/);
  assert.match(page.document.getElementById('app').children[0].textContent, /Train and test across sites/);
});

test('an unavailable train/test pair is distinct from a low score', () => {
  const study = sampleStudy();
  study.cells = study.cells.filter((cell) => cell.train !== 'escalation' || cell.test !== 'routine_dense');
  const page = loadDashboard(study, '#train=escalation&test=routine_dense');
  assert.equal(page.document.getElementById('matrix-inspector-head'), undefined);
  assert.match(page.document.getElementById('app').textContent, /No study data/);
  assert.ok(page.document.getElementById('interval-0-0'));
});

test('URL hash ignores invalid parameters and responds to hashchange', () => {
  const page = loadDashboard(sampleStudy(), '#train=unknown&metric=bogus');
  const selected = page.group('Training site').children.find((n) => n.getAttribute('aria-pressed') === 'true');
  assert.equal(selected.textContent, 'Site A: escalation');
  assert.equal(page.button('AUROC').getAttribute('aria-pressed'), 'true');
  page.triggerHashChange('#train=routine_sparse&metric=ece');
  const updated = page.group('Training site').children.find((n) => n.getAttribute('aria-pressed') === 'true');
  assert.equal(updated.textContent, 'Site C: routine sparse');
  assert.equal(page.button('ECE').getAttribute('aria-pressed'), 'true');
  assert.match(page.location.hash, /train=routine_sparse/);
  assert.match(page.location.hash, /metric=ece/);
});

test('section anchors keep the open comparison and do not overwrite the anchor', () => {
  const page = loadDashboard(sampleStudy(), '#train=routine_dense&test=routine_sparse');
  page.triggerHashChange('#foot');
  assert.ok(page.document.getElementById('matrix-inspector-head'));
  assert.equal(page.location.hash, '#foot');
});

test('policy presets, sliders, and redraw measurements update explorer state cleanly', () => {
  const study = sampleStudy();
  study.explorer.sites.routine_dense = { base_rates: [0.5, 0.4, 0.3], informativeness: 0 };
  const page = loadDashboard(study);
  const presetGroup = page.group('Policy preset');
  presetGroup.children[1].focus();
  presetGroup.children[1].click();
  assert.equal(page.document.getElementById('rate0').value, '0.5');
  assert.equal(page.document.getElementById('inf').value, '0');
  assert.equal(page.document.activeElement?.textContent, 'B routine dense');
  const slider = page.document.getElementById('inf');
  slider.value = '1.75';
  slider.dispatch('input');
  assert.equal(slider.getAttribute('aria-valuetext'), '1.75 severity slope');
  assert.ok(page.group('Policy preset').children.every((btn) => btn.getAttribute('aria-pressed') === 'false'));
  const redraw = page.button('Redraw measurements');
  redraw.focus();
  redraw.click();
  assert.equal(page.document.activeElement?.textContent, 'Redraw measurements');
  assert.match(page.document.getElementById('status').textContent, /draw 2/);
});

test('paired observation tracks share a trajectory and reproduce the sparse reference marks', () => {
  const study = sampleStudy();
  study.explorer.sites.routine_dense = { base_rates: [0.9, 0.9, 0.9], informativeness: 0 };
  study.explorer.sites.routine_sparse = { base_rates: [0.05, 0.05, 0.05], informativeness: 0 };
  const page = loadDashboard(study);
  const track = (name) => page.all().find((node) => node.getAttribute('data-policy-track') === name);
  const marks = (name) => track(name).children.filter((node) => node.getAttribute('data-measurement') === '');
  const xValues = (name) => marks(name).map((node) => node.getAttribute('x'));
  const curve = (name) => track(name).children.find((node) => node.tagName === 'polyline').getAttribute('points');
  const reference = xValues('reference');
  page.button('B routine dense').click();
  const denseCurve = curve('selected');
  assert.ok(marks('selected').length > marks('reference').length);
  assert.deepEqual(xValues('reference'), reference);
  page.button('C routine sparse').click();
  assert.equal(curve('selected'), denseCurve);
  assert.deepEqual(xValues('selected'), xValues('reference'));
  page.button('Redraw measurements').click();
  assert.equal(curve('selected'), denseCurve);
  assert.deepEqual(xValues('selected'), xValues('reference'));
});

test('missing cells, empty explorer patients, and sparse calibration bins degrade gracefully', () => {
  const missingCells = loadDashboard({ label: 'simulated' });
  assert.match(missingCells.document.getElementById('app').textContent, /No study results yet/);

  const edge = sampleStudy();
  edge.explorer.patients = [];
  for (const cell of edge.cells) {
    cell.calibration = [{ count: 5, mean_prediction: 0.2, observed_rate: 0.1 }];
  }
  const page = loadDashboard(edge);
  assert.match(page.document.getElementById('app').textContent, /No example patient timelines/);
  assert.match(page.document.getElementById('app').textContent, /No probability bins contain at least 30 pooled predictions/);
  const svgs = page.byTag('svg');
  assert.ok(svgs.length > 0);
  assert.ok(svgs.every((svg) => !String(svg.getAttribute('viewBox') || '').includes('NaN')));
});

test('matrix curve inspector opens for a cell, syncs URL, and restores focus on close or Escape', () => {
  const page = loadDashboard(sampleStudy());
  const inspect = page.all().find(
    (node) => node.tagName === 'button' && node.getAttribute('aria-label') === 'Inspect curves: A escalation to B routine dense',
  );
  assert.ok(inspect);
  inspect.click();
  assert.equal(page.document.activeElement?.getAttribute('id'), 'matrix-inspector-head');
  assert.match(page.location.hash, /test=routine_dense/);
  const inspector = page.all().find((node) => node.getAttribute('class') === 'matrix-inspector');
  assert.ok(inspector);
  assert.match(inspector.textContent, /Train A escalation · test B routine dense/);
  inspector.keydown('Escape');
  assert.equal(page.document.getElementById('matrix-inspector-head'), undefined);
  assert.equal(page.document.activeElement?.getAttribute('id'), 'interval-0-1');

  const restored = loadDashboard(sampleStudy(), '#train=routine_dense&metric=ece&test=routine_sparse');
  assert.ok(restored.document.getElementById('matrix-inspector-head'));
  restored.button('Close inspector').click();
  assert.equal(restored.document.getElementById('matrix-inspector-head'), undefined);
  assert.equal(restored.document.activeElement?.getAttribute('id'), 'interval-1-2');
});

test('keyboard navigation moves focus across segmented controls, matrix cells, and chart panels', () => {
  const page = loadDashboard(sampleStudy());
  const siteButtons = page.group('Training site').children;
  siteButtons[0].focus();
  const right = siteButtons[0].keydown('ArrowRight');
  assert.equal(right.defaultPrevented, true);
  assert.equal(page.document.activeElement, siteButtons[1]);
  siteButtons[1].keydown('End');
  assert.equal(page.document.activeElement, siteButtons[2]);
  siteButtons[2].keydown('Home');
  assert.equal(page.document.activeElement, siteButtons[0]);

  const summaries = page.byTag('summary').filter((node) => node.getAttribute('data-row') !== null);
  assert.equal(summaries.length, 9);
  summaries[0].focus();
  summaries[0].keydown('ArrowRight');
  assert.equal(page.document.activeElement, summaries[1]);
  summaries[1].keydown('ArrowDown');
  assert.equal(page.document.activeElement, summaries[4]);
  summaries[4].keydown('ArrowUp');
  assert.equal(page.document.activeElement, summaries[1]);
  summaries[1].keydown('ArrowLeft');
  assert.equal(page.document.activeElement, summaries[0]);

  const rocCharts = page.byTag('svg').filter((svg) => String(svg.getAttribute('aria-label') || '').startsWith('ROC curves'));
  assert.equal(rocCharts.length, 3);
  rocCharts[0].focus();
  rocCharts[0].keydown('ArrowRight');
  assert.equal(page.document.activeElement, rocCharts[1]);
  rocCharts[1].keydown('ArrowLeft');
  assert.equal(page.document.activeElement, rocCharts[0]);
});

test('accessibility roles, captions, headers, and descriptions are present', () => {
  const page = loadDashboard(sampleStudy());
  const sections = page.byTag('section');
  assert.ok(sections.length >= 6);
  for (const section of sections) {
    const headingId = section.getAttribute('aria-labelledby');
    assert.ok(headingId, 'section should reference heading via aria-labelledby');
    assert.ok(page.document.getElementById(headingId), `missing heading ${headingId}`);
  }
  const headers = page.byTag('th');
  assert.ok(headers.every((th) => ['col', 'row'].includes(th.getAttribute('scope'))));
  assert.equal(page.byTag('caption').length, 1);
  assert.equal(page.byTag('caption')[0].getAttribute('class'), 'sr');
  const chartSvgs = page.byTag('svg').filter((svg) => svg.getAttribute('role') === 'img');
  assert.equal(chartSvgs.length, 11);
  for (const svg of chartSvgs) {
    assert.equal(svg.getAttribute('tabindex'), '0');
    assert.ok(svg.getAttribute('aria-label'));
    assert.ok(svg.children.some((child) => child.tagName === 'desc'));
  }
});

test('matrix, ROC, calibration, and shift visualizations reflect study data faithfully', () => {
  const study = sampleStudy();
  const target = study.cells.find((c) => c.train === 'escalation' && c.method === 'standard' && c.test === 'routine_dense');
  target.auroc = { mean: 0.712, low: 0.68, high: 0.744 };
  target.ece = { mean: 0.089, low: 0.07, high: 0.108 };
  const page = loadDashboard(study);
  const rows = page.byTag('tr').slice(1);
  assert.equal(rows.length, 3);
  assert.equal(rows[0].getAttribute('aria-current'), 'true');
  assert.equal(rows[0].getAttribute('class'), 'active-row');
  assert.match(rows[0].textContent, /0\.712/);
  const diagCells = page.byTag('td').filter((td) => String(td.getAttribute('class') || '').includes('diag'));
  assert.equal(diagCells.length, 3);

  page.button('ECE').click();
  assert.match(page.byTag('table')[0].textContent, /0\.089/);

  const rocCharts = page.byTag('svg').filter((svg) => String(svg.getAttribute('aria-label') || '').startsWith('ROC curves'));
  const polylines = rocCharts[0].children.filter((node) => node.tagName === 'polyline');
  assert.equal(polylines.length, 2);
  for (const line of polylines) {
    assert.equal(line.getAttribute('points').split(' ').length, study.roc_grid.length);
  }
  const shiftCharts = page.byTag('svg').filter((svg) => String(svg.getAttribute('aria-label') || '').includes('at other sites'));
  assert.equal(shiftCharts.length, 2);
  const foot = page.document.getElementById('foot').textContent;
  assert.match(foot, /Synthetic data only/);
  assert.match(foot, /Seeds 10 to 11/);
});

test('shift interval plots avoid colliding axis ticks and provide exact interval disclosures', () => {
  const study = sampleStudy();
  study.shift[0].ece_rise = { mean: 0.006, low: -0.008, high: 0.012 };
  study.shift[1].ece_rise = { mean: 0.055, low: 0.025, high: 0.116 };
  const page = loadDashboard(study);
  const eceChart = page.byTag('svg').find((svg) => svg.getAttribute('aria-label') === 'ECE rise at other sites');
  const ticks = eceChart.children.filter((node) => node.getAttribute('data-axis-tick') === '');
  const xs = ticks.map((node) => Number(node.getAttribute('x')));
  assert.ok(xs.length >= 2);
  for (let i = 1; i < xs.length; i += 1) {
    assert.ok(xs[i] - xs[i - 1] >= 44, `ticks too close: ${xs.join(', ')}`);
  }
  const shiftDetails = page.byTag('details').filter((node) => node.getAttribute('class') === 'shift-values');
  assert.equal(shiftDetails.length, 2);
  assert.match(shiftDetails[1].textContent, /0\.006/);
  assert.match(shiftDetails[1].textContent, /95% CI -0\.008 to 0\.012/);
});

test('replay scrubs and steps through the same paired marks on a fixed trajectory', () => {
  const page = loadDashboard(sampleStudy());
  const hour = page.document.getElementById('replay-hour');
  const svg = page.group('Synthetic measurement comparison');
  const visibleMarks = () => page.all().filter((node) =>
    node.getAttribute('data-measurement') === '' && node.getAttribute('visibility') !== 'hidden');
  const original = visibleMarks();
  const curves = svg.children.flatMap((track) => track.children.filter((node) => node.tagName === 'polyline'));
  const points = curves.map((curve) => curve.getAttribute('points'));
  assert.match(hour.getAttribute('aria-valuetext'), /^Hour 47 of 47/);

  page.button('Reset').click();
  assert.match(hour.getAttribute('aria-valuetext'), /^Hour 0 of 47/);
  assert.ok(visibleMarks().every((mark) => mark.getAttribute('x') === '22.6'));
  page.button('Step').click();
  assert.match(hour.getAttribute('aria-valuetext'), /^Hour 1 of 47/);

  hour.value = '47';
  hour.dispatch('input');
  assert.deepEqual(visibleMarks(), original);
  assert.deepEqual(curves.map((curve) => curve.getAttribute('points')), points);
});

test('calibration markers share one area scale across methods and panels', () => {
  const study = sampleStudy();
  const stdHome = study.cells.find((c) => c.train === 'escalation' && c.method === 'standard' && c.test === 'escalation');
  const rndHome = study.cells.find((c) => c.train === 'escalation' && c.method === 'randomized' && c.test === 'escalation');
  const stdExt = study.cells.find((c) => c.train === 'escalation' && c.method === 'standard' && c.test === 'routine_dense');
  stdHome.calibration = [
    { count: 200, mean_prediction: 0.1, observed_rate: 0.11 },
    { count: 800, mean_prediction: 0.2, observed_rate: 0.22 },
  ];
  rndHome.calibration = [
    { count: 200, mean_prediction: 0.1, observed_rate: 0.12 },
  ];
  stdExt.calibration = [
    { count: 200, mean_prediction: 0.1, observed_rate: 0.13 },
    { count: 400, mean_prediction: 0.2, observed_rate: 0.21 },
  ];
  const page = loadDashboard(study);
  const charts = page.byTag('svg').filter((svg) => String(svg.getAttribute('aria-label') || '').startsWith('Reliability diagram'));
  const markerArea = (node) => (node.tagName === 'circle'
    ? Math.PI * Number(node.getAttribute('r')) ** 2
    : Number(node.getAttribute('width')) * Number(node.getAttribute('height')));
  const findBinArea = (chart, tag, count) => {
    const marker = chart.children.find((node) => node.tagName === tag && node.textContent.includes(`n=${count}`));
    assert.ok(marker, `missing ${tag} marker for n=${count}`);
    return markerArea(marker);
  };
  const stdArea = findBinArea(charts[0], 'rect', 200);
  const rndArea = findBinArea(charts[0], 'circle', 200);
  const extArea = findBinArea(charts[1], 'rect', 200);
  assert.ok(Math.abs(stdArea - rndArea) < 1e-6);
  assert.ok(Math.abs(stdArea - extArea) < 1e-6);
});

test('footer lists leakage checks and alerts on failures or missing audit', () => {
  const ok = sampleStudy();
  ok.leakage = [{ name: 'patient_split_disjoint', passed: true, detail: '2 seeded splits' }];
  const foot = loadDashboard(ok).document.getElementById('foot');
  assert.match(foot.textContent, /Leakage checks/);
  assert.match(foot.textContent, /Passed: patient_split_disjoint/);
  assert.equal(descendants(foot).some((n) => n.getAttribute?.('role') === 'alert'), false);
  const bad = sampleStudy();
  bad.leakage = [{ name: 'features_ignore_future', passed: false, detail: 'x' }];
  const badFoot = loadDashboard(bad).document.getElementById('foot');
  assert.match(badFoot.textContent, /Failed: features_ignore_future/);
  assert.ok(descendants(badFoot).some((n) => n.getAttribute?.('role') === 'alert'));
  const missing = loadDashboard(sampleStudy()).document.getElementById('foot');
  assert.match(missing.textContent, /not recorded/);
});

test('studies not labelled simulated or missing config are refused with an alert', () => {
  for (const mutate of [(s) => { s.label = 'measured'; }, (s) => { delete s.label; }, (s) => { delete s.config; }]) {
    const study = sampleStudy();
    mutate(study);
    const page = loadDashboard(study);
    const app = page.document.getElementById('app');
    assert.match(app.textContent, /Could not load results/);
    assert.ok(descendants(app).some((n) => n.getAttribute?.('role') === 'alert'));
    assert.equal(app.getAttribute('aria-busy'), 'false');
  }
});

test('the loaded study returns aria-busy to false and exposes the navigation', () => {
  const page = loadDashboard(sampleStudy());
  assert.equal(page.document.getElementById('app').getAttribute('aria-busy'), 'false');
  assert.equal(page.document.getElementById('study-nav').hidden, false);
});

test('release dashboard keeps synthetic disclosure, accessible nav, narrow targets, and reduced-motion gating', () => {
  const study = sampleStudy();
  const page = loadDashboard(study);
  const foot = page.document.getElementById('foot');
  assert.match(foot.textContent, /Synthetic/);
  const html = readFileSync(new URL('../src/vitalshift/web/dashboard.html', import.meta.url), 'utf8');
  assert.match(html, /<a class="skip" href="#app">Skip to study<\/a>/);
  assert.match(html, /<span>Simulated<\/span> Research use only/);
  const styles = readFileSync(new URL('../src/vitalshift/web/styles.html', import.meta.url), 'utf8');
  assert.match(styles, /@media \(max-width: 480px\)[\s\S]*#study-nav[\s\S]*overflow-x: auto/);
  assert.match(styles, /@media \(max-width: 480px\)[\s\S]*min-height: 44px/);
  assert.match(styles, /@media \(prefers-reduced-motion: no-preference\)[\s\S]*transition:/);
  assert.match(styles, /@media \(prefers-reduced-motion: no-preference\)[\s\S]*animation:/);
});

test('the matrix is the main heading and only held-out cells have dashed outlines', () => {
  const page = loadDashboard(sampleStudy());
  assert.deepEqual(page.byTag('h1').map((node) => node.textContent), ['Train and test across sites']);
  const css = readFileSync('src/vitalshift/web/styles.html', 'utf8');
  assert.match(css, /td\.diag \{ outline: 1px dashed/);
  assert.doesNotMatch(css, /\btd \{[^}]*border:|text-transform: uppercase/);
});
