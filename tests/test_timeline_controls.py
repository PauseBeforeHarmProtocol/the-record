"""Behavioral coverage for the archive controls embedded in the public HTML."""
import subprocess
import unittest
from pathlib import Path

ARCHIVE = Path(__file__).resolve().parents[1] / "the-record.html"
CHECK = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(process.argv[1], 'utf8');
const extract = (from,to) => {
  const start = html.indexOf(from, html.indexOf('let activeEra='));
  assert.ok(start >= 0, 'Missing production code: ' + from);
  const end = html.indexOf(to, start + from.length);
  assert.ok(end > start, 'Missing production boundary: ' + to);
  return html.slice(start, end);
};
const node = (id = '') => {
  const classes = new Set(), attrs = new Map();
  return { id, value: '', textContent: '', innerHTML: '', kids: [], dataset: {},
    classList: { add: x => classes.add(x), remove: x => classes.delete(x),
      contains: x => classes.has(x), toggle(x) { if(classes.delete(x)) return false; classes.add(x); return true; } },
    setAttribute(k,v) { attrs.set(k,v); }, getAttribute(k) { return attrs.get(k); },
    setCustomValidity(s) { this.error = s; }, reportValidity() { this.reported = true; },
    insertAdjacentHTML(_,markup) { this.innerHTML += markup; }, appendChild(child) { this.kids.push(child); },
    getBoundingClientRect() { return {left:0,width:100}; },
  };
};
const nodes = new Map();
const get = id => nodes.get(id) || (nodes.set(id, node(id)), nodes.get(id));
const iran = node('iranShortcut'); iran.dataset = {q:'iran-war-2026',year:'2026'};
const week = get('qbPastWeek');
const row = (sort, text, major = 0) => ({sort, year:sort.slice(0,4), era:'term2',
  text, date:sort, hi:major, gp:0, tags:[], sig:'', goal:'', src:[]});
const E = [
  row('1946-06-14','historical context'),
  row('2015-06-16','campaign launch',1),
  row('2025-06-22','Iran 2026 is not the date of this event',1),
  row('2026-11-23','benefits',1),
  row('2026-11-28','another update'),
  row('2026-12-01','Iran funding restriction',0),
  row('2026-12-02','latest monitoring update',0),
];
let selectedYear, groupByYear;
const document = { getElementById:get, querySelectorAll:s=>s==='.qb'?[iran,week]:[], createElement:()=>node() };
const c=vm.createContext({E, YEARS:[...new Set(E.map(e=>e.year))], document, POLS:[], ERAS:[], TOPIC_FOLDERS:[],
  window:{scrollTo(){}}, escapeHTML:s=>s, escapeAttr:s=>s, renderTagBar(){}, showStatic(){},
  Date:class extends Date {constructor(...args){super(...(args.length?args:['2026-12-03T12:00:00Z']));}},
  renderPage:o=>{groupByYear=o?.groupByYear??true;},
});
const inject = (...blocks) => vm.runInContext(blocks.join('\n'),c);
inject(extract('let activeEra=', '// === DEBOUNCE HELPER ==='),
  extract('function filtered()', 'function toggleTimelineOrder()'),
  extract('function renderStatic()', 'function renderPage('),
  extract('const timelineDateFormatters=', 'function doAsk()'),
  extract('function buildTimelinePips()', '/* ── INIT ── */'),
  extract('function openPastWeekTimeline()', 'function renderWeekCard()'));
const run = s => vm.runInContext(s,c);
c.updateYear = y => {selectedYear=y;};
run("function renderYearTabs(){ updateYear(activeYear); } function switchView(view){currentView=view;renderYearTabs();renderStatic();}");
run("currentView='timeline';activeYear='1946';srch='stale';document.getElementById('SI').value=srch;");
c.iranButton=iran;
run("doQueryLookup('iran-war-2026',iranButton);");
assert.equal(selectedYear,'2026');
assert.equal(iran.getAttribute('aria-pressed'),'true');
assert.equal(run("currentFiltered.map(e=>e.sort).join()"),'2026-12-01');
assert.equal(get('dp').value,'');
run("buildTimelinePips();");
assert.match(get('tlLatest').textContent,/Latest: Dec 2, 2026/);
assert.match(get('tlTrack').innerHTML,/class="tl-pip" style="left:100%" data-date="2026-12-02"/);
get('tlLatest').onclick();
assert.equal(selectedYear,'2026');
assert.equal(get('dp').value,'2026-12-02');
assert.equal(get('statTotal').textContent,'1');
assert.equal(get('statMajor').textContent,'0');
assert.equal(iran.getAttribute('aria-pressed'),'false');
assert.equal(groupByYear,false);
assert.equal(run("currentFiltered.map(e=>e.sort).join()"),'2026-12-02');
get('clearDateLookup').onclick();
assert.equal(selectedYear,'all');
assert.equal(get('dp').value,'');
assert.equal(get('statTotal').textContent,String(E.length));
run("doDateLookup('2026-11-29');");
assert.equal(get('statTotal').textContent,'0');
assert.match(get('static').innerHTML,/No entries recorded for this date/);
const [before,after]=get('static').kids.slice(-2);
assert.match(before.textContent,/Nov(?:ember)? 28, 2026/);
assert.match(after.textContent,/December 1, 2026/);
after.onclick();
assert.equal(get('dp').value,'2026-12-01');
run('openPastWeekTimeline();');
assert.equal(selectedYear,'all');
assert.equal(week.getAttribute('aria-pressed'),'true');
assert.equal(run("currentFiltered.map(e=>e.sort).join()"),'2026-12-02,2026-12-01,2026-11-28');
run("toggleTimeline();");
assert.equal(get('tlToggle').getAttribute('aria-expanded'),'false');
run("toggleTimeline();");
assert.equal(get('tlToggle').getAttribute('aria-expanded'),'true');
"""


class TimelineControls(unittest.TestCase):
    def test_production_controls_against_fixed_dates(self):
        result = subprocess.run(
            ["node", "-e", CHECK, str(ARCHIVE)], capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stderr)
