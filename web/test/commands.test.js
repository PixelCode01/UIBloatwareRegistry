import test from 'node:test';
import assert from 'node:assert/strict';
import { scriptFor, uniquePackages } from '../src/lib/commands.js';

const pkg = (name, brand, risk, description = '') => ({ package: name, brand, risk, description });

test('a package listed by several brands keeps its highest risk', () => {
  const list = [pkg('com.a', 'Google', 'safe'), pkg('com.a', 'Samsung', 'caution'), pkg('com.b', 'Google', 'safe')];
  assert.deepEqual(uniquePackages(list).map(p => [p.package, p.risk]), [['com.a', 'caution'], ['com.b', 'safe']]);
});

test('dangerous packages are commented out in the script', () => {
  const script = scriptFor([
    pkg('com.safe', 'Google', 'safe'),
    pkg('com.risky', 'Google', 'dangerous', 'Breaks the launcher'),
  ]);
  const lines = script.trim().split('\n');
  assert.ok(lines.includes('adb shell pm uninstall --user 0 com.safe'));
  assert.ok(lines.includes('# adb shell pm uninstall --user 0 com.risky  # DANGEROUS: Breaks the launcher'));
  assert.ok(lines.some(l => l.startsWith('# Dangerous packages are commented out')));
});

test('no dangerous note when there is nothing dangerous', () => {
  assert.ok(!scriptFor([pkg('com.safe', 'Google', 'safe')]).includes('commented out'));
});

test('list file works with --remove-file: one package per line, notes after #', async () => {
  const { listFileFor } = await import('../src/lib/commands.js');
  const text = listFileFor([
    pkg('com.a', 'Google', 'safe'),
    pkg('com.b', 'Samsung', 'caution', 'Samsung Pay'),
    pkg('com.a', 'Xiaomi', 'dangerous', 'Core service'),
  ]);
  const body = text.split('\n').filter(l => l && !l.startsWith('#'));
  assert.deepEqual(body, ['com.a  # DANGEROUS: Core service', 'com.b  # CAUTION: Samsung Pay']);
});

test('suggest link fills in a package name and a single brand', async () => {
  const { suggestPackageUrl } = await import('../src/lib/commands.js');
  const url = new URL(suggestPackageUrl(' com.miui.extra ', ['Xiaomi']));
  assert.equal(url.searchParams.get('template'), 'new_package_entry.yml');
  assert.equal(url.searchParams.get('package_name'), 'com.miui.extra');
  assert.equal(url.searchParams.get('brand'), 'Xiaomi');
  const plain = new URL(suggestPackageUrl('weather app', ['Xiaomi', 'Oppo']));
  assert.equal(plain.searchParams.get('package_name'), null);
  assert.equal(plain.searchParams.get('brand'), null);
});

test('restore script lists each package once', async () => {
  const { restoreScriptFor } = await import('../src/lib/commands.js');
  const lines = restoreScriptFor([pkg('com.a', 'Google', 'safe'), pkg('com.a', 'Samsung', 'caution'), pkg('com.b', 'Google', 'dangerous')]).trim().split('\n');
  assert.deepEqual(lines.slice(1), ['adb shell cmd package install-existing --user 0 com.a', 'adb shell cmd package install-existing --user 0 com.b']);
});

test('disable script uses pm disable-user and explains pm enable', () => {
  const script = scriptFor([pkg('com.a', 'Samsung', 'safe'), pkg('com.d', 'Samsung', 'dangerous')], { disable: true });
  assert.ok(script.includes('adb shell pm disable-user --user 0 com.a'));
  assert.ok(script.includes('# adb shell pm disable-user --user 0 com.d'));
  assert.ok(script.includes('adb shell pm enable --user 0 <package>'));
  assert.ok(!script.includes('pm uninstall'));
});

test('undoing disable enables each app once for user zero', async () => {
  const { restoreScriptFor } = await import('../src/lib/commands.js');
  const apps = [pkg('com.a', 'Google', 'safe'), pkg('com.a', 'Samsung', 'safe')];
  const script = restoreScriptFor(apps, { enable: true });
  assert.deepEqual(script.trim().split('\n').slice(1), ['adb shell pm enable --user 0 com.a']);
});

test('brand filters cannot hide a higher risk', async () => {
  const { applyHighestRisk } = await import('../src/lib/commands.js');
  const apps = [
    pkg('com.a', 'Google', 'safe'),
    pkg('com.a', 'Samsung', 'caution'),
    pkg('com.b', 'Samsung', 'dangerous'),
    pkg('com.b', 'Google', 'safe'),
  ];
  const visible = applyHighestRisk(apps).filter(app => app.brand === 'Google');
  assert.deepEqual(visible.map(p => p.risk), ['caution', 'dangerous']);
  for (const disable of [false, true]) {
    const commands = scriptFor(visible, { disable }).split('\n').filter(line => line.startsWith('adb '));
    assert.equal(commands.length, 1);
    assert.match(commands[0], /\bcom\.a\b/);
  }
});
