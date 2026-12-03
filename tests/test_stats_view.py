import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]

class StatsViewTest(unittest.TestCase):
    def test_stats_deep_link_and_count_come_from_canonical_timeline(self):
        html = (ROOT / "the-record.html").read_text()
        section = html.split("<!-- STATS VIEW -->",1)[1].split("<!-- METHODOLOGY VIEW -->",1)[0]
        self.assertIn("stats:'stats'", html)
        self.assertIn("getElementById('statsView').classList.toggle('show',view==='stats')", html)
        self.assertEqual(section.count('id="statsCurrent20261203"'), 1)
        self.assertIn('Current snapshot · December 3, 2026', section)
        self.assertIn('$6.1 billion', section)
        self.assertIn('did not publish October headline', section)
        self.assertIn('id="statsHistorical20261203"', section)
        self.assertNotIn("May 30 (today)", section)
        code = re.search(r"<script>(.*?)</script>", section, re.S).group(1)
        meta = json.loads((ROOT / "data/archive_metrics.json").read_text())
        legacy_text = re.search(r'<script type="application/json" id="dataEntries">(.*?)</script>', html, re.S).group(1)
        legacy = [row for row in json.loads(legacy_text) if row['review_status'] != 'superseded']
        current = [row for row in json.loads((ROOT / "data/current_entries.json").read_text()) if row['scope'] == 'national']
        timeline = [{'sort':row['sort']} for row in legacy]+[{'sort':row['date']} for row in current]
        count = meta['totals']['full_archive_runtime_entries']
        end = max(row['sort'] for row in timeline)
        wrapper = '''
const total = {firstChild: {textContent:''}};
const document = {getElementById(id){if(id==='statsCanonicalTotal')return total;}, addEventListener(name, callback){if(name==='DOMContentLoaded')callback();}};
const E = %s;
const CURRENT_LAYER_META={version:'checked'};
%s
process.stdout.write(total.firstChild.textContent);
''' % (json.dumps(timeline), code)
        out = subprocess.run(['node','-'], input=wrapper,text=True, capture_output=True, check=True)
        self.assertEqual(out.stdout, f'{count:,} active entries in this timeline release · newest dated entry {end}. See the ')

if __name__ == '__main__':
    unittest.main()
