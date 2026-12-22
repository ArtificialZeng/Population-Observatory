from replay import *
import json
from pathlib import Path
names={t['LocID']:t['location']for t in read('locations')}
totals=read('matched');ids=sorted({t['id']for t in totals}-{'900'},key=names.get)
p={(t['month'],t['id'],int(t['year'])):[int(t['children22']),int(t['children24'])]for t in totals}
d=[[i,names[i],*[[p[m,i,y]for y in range(1950,2022)]for m in ['january','july']]]for i in ids]
s=Path('story.html').read_text().replace('@@series@@',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
Path('NineYears.html').write_text(s)
