from calculate import read
import json
from pathlib import Path
rows={}
for r in read('trend'):
 k='-'.join([r['date'],r['under'],r['span']])
 rows.setdefault(k,[]).append([int(r[x])for x in ['year','declining','children','total','world_change','loss','gain']]+[float(r['start_share'])])
s=Path('template.html').read_text().replace('@@data@@',json.dumps(rows,separators=(',',':')))
Path('ChildShift.html').write_text(s)
