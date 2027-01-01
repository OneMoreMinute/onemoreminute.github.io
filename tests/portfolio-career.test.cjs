const {test} = require('node:test');
const {check} = require('./sync_portfolio_career.cjs');
test('both career entries match canonical portfolio source', check);

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
test('decision ownership belongs only to final acceptance step and career wording differs', () => {
  const files = ['Sean_Ying/index.html', 'career/index.html', 'Sean_Ying/career/index.html'];
  for (const file of files) {
    const html = fs.readFileSync(path.resolve(__dirname, '..', file), 'utf8');
    const flow = html.match(/<section class="p97-agent-shift[\s\S]*?<\/figure><\/div><\/section>/)?.[0];
    assert.ok(flow, file);
    const caption = flow.match(/<figcaption>[\s\S]*?<\/figcaption>/)?.[0];
    assert.ok(caption && !caption.includes('p97-role'), file + ': no global decision badge');
    const steps = [...flow.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(m => m[1]);
    assert.equal(steps.length, 4);
    assert.equal(steps.slice(0, 3).filter(s => s.includes('p97-role')).length, 0);
    assert.ok(steps[3].includes('<strong>驗收成果</strong><small>採用或修正</small><span class="p97-role" data-career-copy="由權責主管決策">由委託方決策</span>'), file + ': final acceptance owns decision');
    assert.equal((flow.match(/class="p97-role"/g) || []).length, 1);
  }
});
