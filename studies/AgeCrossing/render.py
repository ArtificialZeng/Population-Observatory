from series import rows
from pathlib import Path
import json
def numeric(v):
 if v=='':return None
 return int(v)
w={sex:{}for sex in ['total','female','male','igme']}
for r in rows('counts'):
 w[r['sex']][r['year']]=[int(r[k])for k in ('over90','nineties','u5','u10')]
for r in rows('comparison'):
 if r['igme']:w['igme'][r['year']]=[int(r[k])for k in ('over90','nineties','igme')]+[None,int(r['lower']),int(r['upper'])]
iso={r["id"]:r["code"]for r in rows("iso")}
geo=[[int(r['id']),r['name'],int(r['over90']),int(r['u5']),int(r['gap23_without']),r['first_without'],iso[r['id']]]for r in rows('locations_test')]
data=json.dumps([w,geo],separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
Path('AgeCrossing.html').write_text(Path('template.html').read_text().replace('__DATA__',data))
