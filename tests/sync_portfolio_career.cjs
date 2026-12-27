// Generate the standalone career entry from the authoritative portfolio page.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const sourcePath = path.resolve(__dirname, '../Sean_Ying/index.html');
const targetPath = path.resolve(__dirname, '../Sean_Ying/career/index.html');
function generatedHtml() {
  const source = fs.readFileSync(sourcePath, 'utf8').replace(/\r\n/g, '\n');
  const marker = '<html lang="zh-Hant-TW"><head>';
  assert.equal(source.split(marker).length, 2, 'Unexpected portfolio header');
  const html = source.replace(marker, '<html lang="zh-Hant-TW" data-view="career"><head>\n<meta name="robots" content="noindex,nofollow">\n<!-- Generated from ../index.html; run node tests/sync_portfolio_career.cjs -->')
    .replace(/((?:href|src|data-original-src)=")\.\//g, '$1../')
    .replace(/(url\(["']?)\.\//g, '$1../');
  assert.ok(!/(?:href|src|data-original-src)="\.\/|url\(["']?\.\//.test(html), 'Unrebased relative asset');
  return html;
}
function check() {
  assert.equal(fs.readFileSync(targetPath, 'utf8').replace(/\r\n/g, '\n'), generatedHtml(), 'Career entry is stale; run node tests/sync_portfolio_career.cjs');
}
if (require.main === module) {
  if (!process.argv.includes('--check')) {
    fs.mkdirSync(path.dirname(targetPath), {recursive:true});
    fs.writeFileSync(targetPath, generatedHtml(), 'utf8');
  }
  check();
  console.log('PASS: career entry exactly matches the canonical portfolio source');
}
module.exports = {check};
