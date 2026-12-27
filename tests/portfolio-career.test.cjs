const {test} = require('node:test');
const {check} = require('./sync_portfolio_career.cjs');
test('career entry matches canonical portfolio source', check);
