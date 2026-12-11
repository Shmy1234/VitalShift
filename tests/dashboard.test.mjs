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
