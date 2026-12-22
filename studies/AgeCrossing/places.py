"""Audit geographical concentration using 237 country/area aggregates."""
from pathlib import Path
from collections import defaultdict
import csv,gzip,hashlib
def names():
 return {int(t['LocID']):t['location']for t in csv.DictReader(open('locations.csv')) if t['LocID']!='900'}
def save(name,header,rows):
 with open(name+'.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
def group():
 seg=defaultdict(lambda:[0,0,0,0,0])
 with gzip.open('ages.csv.gz','rt')as f:
  src=csv.reader(f);next(src)
  for i,t,a,m,fe,n in src:
   i,t,a,n=map(int,(i,t,a,n))
   k=0 if a<5 else 1 if a<90 else 2 if a<95 else 3 if a<100 else 4
   seg[i,t][k]+=n
 nameset=set(names())|{900}
 assert len(seg)==len(nameset)*74 and set(y for i,y in seg)==set(range(1950,2024))
 rows=[[i,y,*seg[i,y]]for i in sorted(nameset)for y in range(1950,2024)]
 assert all(min(r[2:])>=0 for r in rows)
 save('areas','id year u5 a5_89 a90_94 a95_99 a100',rows)
def run():
 nm=names();assert len(nm)==237 and 900 not in nm;p={}
 for r in csv.DictReader(open('areas.csv')):
  k=(int(r['id']),int(r['year']));assert k not in p
  p[k]=int(r['u5']),sum(int(r[a])for a in ['a90_94','a95_99','a100'])
 def gap(i,y):return p[i,y][1]-p[i,y][0]
 years=range(1950,2024);results=[];places=[];deletions=[]
 for y in years:
  order=sorted(nm,key=lambda i:-gap(i,y))
  a,b=p[900,y];d=b-a
  ac,bc=[sum(p[i,y][j]for i in nm)for j in (0,1)]
  q=[gap(i,y) for i in order];k=0;tt=d
  while tt>0:tt-=q[k];k+=1
  results.append([y,a,b,ac,bc,ac-a,bc-b,sum(x>0 for x in q),q.count(0),sum(x<0 for x in q),sum(d<=x for x in q)if d>0 else '',k if d>0 else '',','.join(nm[i]for i in order[:k])])
  if y>=2019:print('year',results[-1])
 for i,label in nm.items():
  young,old=p[i,2023]
  rows=[gap(i,y)for y in range(2019,2024)]
  flips=[y for y in years if gap(900,y)-gap(i,y)>0]
  places.append([i,label,young,old,*rows,rows[-1]-rows[0],gap(900,2023)-rows[-1],min(flips,default='')])
 places.sort(key=lambda r:-r[8])
 print(places[:3],places[-2:])
 save('locations_test','id name u5 over90 gap19 gap20 gap21 gap22 gap23 change gap23_without first_without',places)
 save('balance','year u5 over90 sum_u5 sum_over90 diff_u5 diff_over90 n_plus n_tie n_minus flips min_drop example',results)
if __name__=='__main__':
 import sys
 if '--full'in sys.argv:group()
 run()
