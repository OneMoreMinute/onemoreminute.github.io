// Generate both standalone career entries from the authoritative portfolio page.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const sourcePath = path.resolve(__dirname, '../Sean_Ying/index.html');
const entries = [
  {targetPath: path.resolve(__dirname, '../career/index.html'), assetPrefix: '../Sean_Ying/'},
  {targetPath: path.resolve(__dirname, '../Sean_Ying/career/index.html'), assetPrefix: '../'},
];
function generatedHtml(assetPrefix) {
  const source = fs.readFileSync(sourcePath, 'utf8').replace(/\r\n/g, '\n');
  const marker = '<html lang="zh-Hant-TW"><head>';
  assert.equal(source.split(marker).length, 2, 'Unexpected portfolio header');
  const html = source.replace(marker, '<html lang="zh-Hant-TW" data-view="career"><head>\n<meta name="robots" content="noindex,nofollow">\n<link rel="canonical" href="https://onemoreminute.github.io/career/">\n<!-- Generated from Sean_Ying/index.html; run node tests/sync_portfolio_career.cjs -->')
    .replace(/((?:href|src|data-original-src)=")\.\//g, (_, attr) => attr + assetPrefix)
    .replace(/(url\(["']?)\.\//g, (_, attr) => attr + assetPrefix);
  assert.ok(!/(?:href|src|data-original-src)="\.\/|url\(["']?\.\//.test(html), 'Unrebased relative asset');
  return html;
}
function check() {
  for (const {targetPath, assetPrefix} of entries) {
    assert.equal(fs.readFileSync(targetPath, 'utf8').replace(/\r\n/g, '\n'), generatedHtml(assetPrefix), 'Career entry is stale: '+ targetPath +'; run node tests/sync_portfolio_career.cjs');
  }
}
if (require.main === module) {
  if (!process.argv.includes('--check')) {
    for (const {targetPath, assetPrefix} of entries) {
      fs.mkdirSync(path.dirname(targetPath), {recursive:true});
      fs.writeFileSync(targetPath, generatedHtml(assetPrefix), 'utf8');
    }
  }
  check();
  console.log('PASS: both career entries exactly match the canonical portfolio source');
}
module.exports = {check};
