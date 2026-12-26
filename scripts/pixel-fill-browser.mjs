// Verification-phase gate, deliberately separate from the focused Node suite.
// npm run test:browser -- <expected-staged-pack-sha256>
// Uses installed Chrome (or CHROME_PATH); never downloads a browser or calls a game setter.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync, spawn } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { once } from 'node:events';
import { setTimeout as delay } from 'node:timers/promises';
import { chromium } from 'playwright-core';

const expected = process.argv[2];
assert.match(expected ?? '', /^[a-f0-9]{64}$/, 'supply the intended release pack SHA-256');
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
assert.equal(digest(readFileSync('public/play/pixel-fill/index.pck')), expected, 'intended release must be staged first');
execFileSync(process.execPath, ['node_modules/astro/bin/astro.mjs', 'build'], { stdio: 'inherit' });
const origin = 'http://127.0.0.1:15432';
const directory = `.hooray/reports/pixel-fill/${expected}`;
mkdirSync(directory, { recursive: true });
const report = { packSha256: expected, startedAt: new Date().toISOString(), outcomes: [] };
const preview = spawn(process.execPath, ['node_modules/astro/bin/astro.mjs', 'preview', '--host', '127.0.0.1', '--port', '15432'], { stdio: ['ignore', 'pipe', 'pipe'] });
let serverOutput = '';
preview.stdout.on('data', data => { serverOutput += data; });
preview.stderr.on('data', data => { serverOutput += data; });
let browser;
try {
  for (let attempt = 0; attempt < 100; attempt++) {
    assert.equal(preview.exitCode, null, `preview exited: ${serverOutput}`);
    // A port-collision diagnostic can arrive before the replacement URL.
    assert.ok(!/Port 15432 is in use/i.test(serverOutput), 'port 15432 must be available');
    assert.ok(!/http:\/\/(?:localhost|127\.0\.0\.1):(?!15432\b)\d+\//.test(serverOutput), 'preview must not switch ports');
    if (/http:\/\/127\.0\.0\.1:15432\/(?:\s|\x1b|$)/.test(serverOutput)) break;
    await delay(100);
  }
  assert.ok(!/Port 15432 is in use/i.test(serverOutput), 'port 15432 must be available');
  assert.ok(/http:\/\/127\.0\.0\.1:15432\/(?:\s|\x1b|$)/.test(serverOutput), `preview did not report its ready URL: ${serverOutput}`);
  browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH ?? '/usr/bin/google-chrome',
    headless: true,
    args: ['--enable-unsafe-swiftshader'],
  });
  for (const settings of [
    { name: 'desktop', viewport: { width: 1280, height: 960 }, hasTouch: false },
    { name: 'touch', viewport: { width: 432, height: 936 }, hasTouch: true, isMobile: true },
  ]) {
    const { name, ...options } = settings;
    const context = await browser.newContext(options);
    const page = await context.newPage();
    page.setDefaultTimeout(180_000); // Certification may be slow under software WebGL.
    const outcome = { name, viewport: settings.viewport, errors: [], requestsFailed: [], steps: [] };
    report.outcomes.push(outcome);
    page.on('pageerror', error => outcome.errors.push(String(error)));
    page.on('console', message => { if (message.type() === 'error') outcome.errors.push(message.text()); });
    page.on('requestfailed', request => outcome.requestsFailed.push(`${request.url()}: ${request.failure()?.errorText}`));
    page.on('response', response => { if (response.status() >= 400) outcome.errors.push(`HTTP ${response.status()} ${response.url()}`); });
    // Only the site's existing Google Fonts dependencies may leave the preview.
    const allowedOrigins = new Set([origin, 'https://fonts.googleapis.com', 'https://fonts.gstatic.com']);
    await context.route('**/*', route => {
      const url = new URL(route.request().url());
      if (allowedOrigins.has(url.origin) || ['data:', 'blob:'].includes(url.protocol)) return route.continue();
      outcome.errors.push(`unexpected external request: ${url.href}`);
      return route.abort();
    });
    const cdp = settings.hasTouch ? await context.newCDPSession(page) : null;
    const input = async (x, y) => {
      if (settings.hasTouch) await page.touchscreen.tap(x, y);
      else await page.mouse.click(x, y);
    };
    const state = async frame => JSON.parse(await frame.locator('#pixel-status').textContent());
    const waitMode = async (frame, mode) => {
      await frame.waitForFunction(value => {
        try { return JSON.parse(document.querySelector('#pixel-status').textContent).mode === value; }
        catch { return false; }
      }, mode, { timeout: 180_000 });
      return state(frame);
    };
    const press = async (frame, key) => {
      const current = await state(frame);
      assert.ok(current.buttons[key], `runtime button exists: ${key}`);
      const box = await frame.locator('canvas').boundingBox();
      assert.ok(box);
      const [x, y] = current.buttons[key];
      await input(box.x + x * box.width, box.y + y * box.height);
    };
    const screenshot = async label => {
      await page.screenshot({ path: `${directory}/${name}-${label}.png`, fullPage: true });
    };
    try {
      await page.goto(`${origin}/games/`);
      await page.locator('a[href="/games/pixel-fill"]').first().click();
      assert.match(page.url(), /\/games\/pixel-fill\/?$/);
      await page.locator('[data-play]').click();
      const iframe = page.locator('iframe[title="Hooray! Pixel Fill"]');
      const frame = await (await iframe.elementHandle()).contentFrame();
      assert.ok(frame);
      await waitMode(frame, 'menu');
      outcome.steps.push('catalog → detail → Play → actual runtime menu');
      // Check the served bytes, not merely the source file on disk.
      const response = await context.request.get(`${origin}/play/pixel-fill/index.pck`);
      assert.equal(response.status(), 200);
      assert.equal(digest(await response.body()), expected);
      await press(frame, 'campaign');
      const initial = await waitMode(frame, 'playing');
      assert.equal(initial.blocks.length, 12);
      assert.equal(initial.subjects.length, 14);
      await screenshot('playing');
      const move = legalMove(initial);
      assert.ok(move, 'initial board must offer a legal container drag');
      const box = await frame.locator('canvas').boundingBox();
      const [bx, by, bw, bh] = initial.board;
      const point = (cell, block) => {
        let x = cell % initial.columns + block.width / 2;
        let y = Math.floor(cell / initial.columns) + block.height / 2;
        if (initial.wide) [x, y] = [y, x];
        return {
          x: box.x + (bx + x * bw / (initial.wide ? initial.rows : initial.columns)) * box.width,
          y: box.y + (by + y * bh / (initial.wide ? initial.columns : initial.rows)) * box.height,
        };
      };
      const start = point(move.block.cell, move.block);
      const end = point(move.target, move.block);
      if (cdp) {
        const touch = (x, y) => [{ x, y, id: 0, radiusX: 3, radiusY: 3, force: 1 }];
        await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: touch(start.x, start.y) });
        for (let step = 1; step <= 12; step++) {
          await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: touch(start.x + (end.x - start.x) * step / 12, start.y + (end.y - start.y) * step / 12) });
          await delay(25);
        }
        await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
      } else {
        await page.mouse.move(start.x, start.y);
        await page.mouse.down();
        await page.mouse.move(end.x, end.y, { steps: 12 });
        await page.mouse.up();
      }
      await frame.waitForFunction(({ id, target }) => JSON.parse(document.querySelector('#pixel-status').textContent).blocks[id].cell === target,
        { id: move.block.id, target: move.target });
      outcome.steps.push(`${name} drag: block ${move.block.id}, cell ${move.block.cell} → ${move.target}`);
      await screenshot('dragged');
      await press(frame, 'restart');
      await waitMode(frame, 'playing');
      await frame.waitForFunction(blocks => {
        const current = JSON.parse(document.querySelector('#pixel-status').textContent);
        return current.drained === 0 && current.blocks.every((block, i) => block.cell === blocks[i].cell && block.left === blocks[i].left);
      }, initial.blocks);
      outcome.steps.push('Restart restores original cells/capacities and zero drained');
      await page.reload();
      await page.locator('[data-play]').click();
      const reloaded = await (await iframe.elementHandle()).contentFrame();
      await waitMode(reloaded, 'menu');
      await press(reloaded, 'campaign');
      await waitMode(reloaded, 'playing');
      outcome.steps.push('reload → Play → new playable puzzle');
      await page.goto(`${origin}/play/pixel-fill/`);
      await waitMode(page.mainFrame(), 'menu');
      await press(page.mainFrame(), 'campaign');
      await waitMode(page.mainFrame(), 'playing');
      await screenshot('direct');
      outcome.steps.push('direct /play/pixel-fill/ → playable puzzle');
      assert.deepEqual(outcome.errors, [], 'no console/page/HTTP errors');
      assert.deepEqual(outcome.requestsFailed, [], 'no failed requests');
      outcome.passed = true;
    } catch (error) {
      outcome.passed = false;
      outcome.failure = String(error.stack ?? error);
      await screenshot('failure').catch(() => {});
      throw error;
    } finally {
      await context.close();
    }
  }
  report.passed = true;
} finally {
  report.finishedAt = new Date().toISOString();
  report.previewOutput = serverOutput;
  writeFileSync(`${directory}/results.json`, JSON.stringify(report, null, 2));
  await browser?.close();
  if (preview.exitCode === null) {
    const exited = once(preview, 'exit');
    preview.kill('SIGTERM');
    await exited;
  }
  console.log(`Browser evidence: ${directory}/results.json (screenshots require visual review)`);
}

function legalMove(current) {
  const occupied = new Map();
  const footprint = (cell, block) => Array.from({ length: block.width * block.height }, (_, index) =>
    cell + index % block.width + Math.floor(index / block.width) * current.columns);
  for (const block of current.blocks.filter(block => block.left > 0)) {
    for (const cell of footprint(block.cell, block)) occupied.set(cell, block.id);
  }
  for (const block of current.blocks.filter(block => block.left > 0)) {
    for (const target of [block.cell - current.columns, block.cell + current.columns, block.cell - 1, block.cell + 1]) {
      const x = target % current.columns;
      const y = Math.floor(target / current.columns);
      if (target < 0 || x + block.width > current.columns || y + block.height > current.rows) continue;
      if (Math.abs(x - block.cell % current.columns) + Math.abs(y - Math.floor(block.cell / current.columns)) !== 1) continue;
      if (footprint(target, block).every(cell => !occupied.has(cell) || occupied.get(cell) === block.id)) return { block, target };
    }
  }
  return null;
}
