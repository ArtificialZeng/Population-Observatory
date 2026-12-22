from collections import defaultdict
from decimal import Decimal
import csv,itertools,math,datetime
def read(n):return csv.DictReader(open(n+'.csv'))
def save(n,h,rows):
 with open(n+'.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
p=defaultdict(lambda:[0]*4)
for r in read('population'):
 if int(r['age'])<20:p[int(r['id']),int(r['year'])][int(r['age'])//5]=int(Decimal(r['PopTotal'])*1000)
years=list(range(1950,2024));codes=sorted({k for k,y in p}-{900});out=[];allr=[]
for group in [[],[156,356]]+[[k]for k in codes]:
 vals=[]
 for y in years:
  v=[p[900,y][i]-sum(p[c,y][i]for c in group)for i in range(4)];gap=min(v[1:])-v[0];vals.append(gap)
  if len(group)!=1:allr.append(['both'if group else'world',y,*v,gap])
 out.append([','.join(map(str,group))or'world',next((y for y,g in zip(years,vals)if g>0),''),next((y for i,y in enumerate(years[:-2])if min(vals[i:i+3])>0),''),sum(g>0 for g in vals),vals[-1]])
print('cohort',out[:2],sorted(set(str(r[2])for r in out[2:])));save('age_groups_exclusions','skip first triple years gap',out);save('age_groups_global','sample year age0 age5 age10 age15 gap',allr)
