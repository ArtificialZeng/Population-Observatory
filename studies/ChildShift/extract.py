"""Rebuild the local age totals from WPP 2024. The two source files are optional for offline use."""
import csv,gzip,hashlib
from decimal import Decimal as D
from pathlib import Path
def extract():
 names={r['LocID']:r['location']for r in csv.DictReader(open('locations.csv'))}
 rows=[]
 for r in csv.DictReader(open('sources.csv')):
  key=r['period'];f=r['filename']
  assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==r['sha256']
  p={}
  with gzip.open(f,'rt',encoding='utf-8-sig')as s:
   for t in csv.DictReader(s):
    i=t['LocID'];y=int(t['Time']);a=int(t['AgeGrpStart'])
    if i not in names or y>2023 or a>=20 or t['Variant']!='Medium':continue
    assert t['LocTypeName']in ('World','Country/Area')and t['AgeGrpSpan']=='5'
    assert (i,y,a)not in p and y>=1950
    n=D(t['PopTotal'])*1000;assert n==int(n)
    p[i,y,a]=int(n)
  assert len(p)==238*74*4
  for y in range(1950,2024):
   for i in sorted(names,key=int):
    rows.append([key,y,i,*[p[i,y,a]for a in (0,5,10,15)]])
 with open('cohorts.csv','w')as o:
  w=csv.writer(o,lineterminator='\n');w.writerow('period year id a0 a5 a10 a15'.split());w.writerows(rows)
if __name__=='__main__':extract()
