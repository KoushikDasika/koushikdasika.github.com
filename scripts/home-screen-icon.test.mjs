import assert from 'node:assert/strict';
import { test } from 'node:test';
import fs from 'node:fs';

// An iPhone takes a Home Screen icon from the site's root addresses, not from
// the page's own <link rel="apple-touch-icon">: with a 404 there it draws a
// letter instead. A site has one root, so one icon serves every page: that of
// the game being built now.
const icons = 'public/assets/images/games/icons';
const source = `${icons}/night-heron/apple-touch-icon.png`;
const rootCopies = ['public/apple-touch-icon.png', 'public/apple-touch-icon-precomposed.png'];

test('the site root serves the Home Screen icon an iPhone asks for', () => {
  const icon = fs.readFileSync(source);
  for (const copy of rootCopies) {
    assert.ok(fs.existsSync(copy), `${copy} is missing`);
    assert.ok(fs.readFileSync(copy).equals(icon), `${copy} differs from ${source}`);
  }
});

test('every game\'s Home Screen icon is a 180 by 180 PNG with no transparency', () => {
  const games = fs.readdirSync(icons);
  assert.ok(games.length >= 2);
  for (const game of games) {
    const icon = fs.readFileSync(`${icons}/${game}/apple-touch-icon.png`);
    assert.equal(icon.subarray(0, 8).toString('hex'), '89504e470d0a1a0a', game);
    assert.equal(icon.subarray(12, 16).toString('latin1'), 'IHDR', game);
    assert.equal(icon.readUInt32BE(16), 180, game);
    assert.equal(icon.readUInt32BE(20), 180, game);
    // Color type 2 is RGB with no alpha channel: iOS paints transparent pixels black.
    assert.equal(icon.readUInt8(25), 2, `${game}: color type`);
  }
});
