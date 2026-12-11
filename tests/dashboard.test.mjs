import assert from 'node:assert/strict';
import test from 'node:test';
import { loadDashboard, sampleStudy } from './dashboard-harness.mjs';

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
  const details = page.all().filter((node) => node.tagName === 'details');
  assert.ok(details.length >= 9);
  assert.match(details[0].textContent, /95% CI/);
});

test('theme toggle switches dark and light modes and persists to storage', () => {
  const page = loadDashboard(sampleStudy());
  const toggle = page.document.getElementById('theme');
  assert.equal(page.document.documentElement.getAttribute('data-theme'), 'dark');
  assert.equal(toggle.textContent, 'Light');
  assert.equal(toggle.getAttribute('aria-pressed'), 'false');
  toggle.click();
  assert.equal(page.document.documentElement.getAttribute('data-theme'), 'light');
  assert.equal(toggle.textContent, 'Dark');
  assert.equal(toggle.getAttribute('aria-pressed'), 'true');
  assert.equal(page.storage.get('vitalshift-theme'), 'light');
  assert.match(page.document.getElementById('status').textContent, /light theme/);
  toggle.click();
  assert.equal(page.document.documentElement.getAttribute('data-theme'), 'dark');
  assert.equal(page.storage.get('vitalshift-theme'), 'dark');
});

test('saved theme and URL theme parameter initialize theme mode', () => {
  const restored = loadDashboard(sampleStudy(), { storage: { 'vitalshift-theme': 'light' } });
  assert.equal(restored.document.documentElement.getAttribute('data-theme'), 'light');
  const hashTheme = loadDashboard(sampleStudy(), '#theme=light&train=routine_sparse');
  assert.equal(hashTheme.document.documentElement.getAttribute('data-theme'), 'light');
  assert.equal(hashTheme.storage.get('vitalshift-theme'), undefined);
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
  const svgs = page.byTag('svg');
  assert.ok(svgs.length > 0);
  assert.ok(svgs.every((svg) => !String(svg.getAttribute('viewBox') || '').includes('NaN')));
});
