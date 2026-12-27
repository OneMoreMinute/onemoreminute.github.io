const {test} = require('node:test');
const {check} = require('./sync_portfolio_career.cjs');
test('both career entries match canonical portfolio source', check);
