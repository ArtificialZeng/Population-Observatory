import csv,itertools,collections
from pathlib import Path
data=collections.defaultdict(dict)
for t in csv.DictReader(open('world.csv')):
 for g in ('deaths','male','female'):data[int(t['year']),g][int(t['age'])]=int(t[g])
results=[]
for y in range(1950,2024):
 row=[y]
 for sex in ('deaths','male','female'):
  v=data[y,sex];assert len(v)==101;total=sum(v.values())
  row.extend([next(a for a,r in enumerate(itertools.accumulate(v[x]for x in range(101))) if r*4>=q*total)for q in (1,2,3)])
 vals=data[y,'deaths'];row.extend([sum(vals.values()),sum(vals[a]for a in range(70,101))])
 results.append(row)
with open('medians.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('year lower median upper m25 m50 m75 f25 f50 f75 total ge70'.split());w.writerows(results)
print(results[-1],results[-2]);assert [r[0]for r in results if r[2]>=70]==[2023]
