import gzip,csv
from decimal import Decimal
from collections import Counter
from pathlib import Path
import hashlib
def integer(s):
 v=Decimal(s)*1000
 assert int(v)==v and v>=0,s
 return int(v)
if __name__=='__main__':
 file=Path('death.csv.gz')
 assert hashlib.sha256(file.read_bytes()).hexdigest()=='3b397a01439b7e985be4b7ce285d57e4f648dcc641b351e780e53f7aa35e13fa'
 keys=set(['900'])|{r['LocID']for r in csv.DictReader(open('locations.csv'))}
 yrs=Counter();maxdiff=Counter()
 with gzip.open(file,'rt',encoding='utf-8-sig')as f, gzip.open('ages.csv.gz','wt')as g,open('world.csv','w')as h:
  inp=csv.reader(f);head=next(inp);assert head[17:]==['DeathMale','DeathFemale','DeathTotal']
  out=csv.writer(g,lineterminator='\n');out.writerow('id year age male female deaths'.split());w=csv.writer(h,lineterminator='\n');w.writerow('id year age male female deaths'.split())
  for r in inp:
   if r[1]not in keys:continue
   assert r[11]=='Medium'and 1950<=int(r[12])<=2023
   v=list(map(integer,r[17:]))
   rec=[r[1],r[12],r[15]]+v
   if r[1]=='900':w.writerow(rec)
   out.writerow(rec);maxdiff[v[0]+v[1]-v[2]]+=1;yrs[r[1],r[12]]+=1
 print(len(yrs),Counter(yrs.values()),maxdiff.most_common(5))
