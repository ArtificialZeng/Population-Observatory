import json
from pathlib import Path
from shift import load
annual={str(v):{r['year']:int(r['other'])for r in load('annual')if int(r['edition'])==v}for v in [2022,2024]}
data={'years':annual,'places':[[r['area'],int(r['old_change']),int(r['new_change']),int(r['revision'])]for r in load('drivers')if r['code']not in ('156','356')]}
Path('BirthRevisions.html').write_text(Path('template.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':')).replace('<','\\u003c')))
