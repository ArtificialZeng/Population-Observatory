"""Independent checks against the historical extracts using integer SQL aggregation."""
import sqlite3,csv,sys,gzip,hashlib
from pathlib import Path
def table(k):
 with open(k+'.csv',newline='')as f:return list(csv.DictReader(f))
def check():
 db=sqlite3.connect(':memory:');q=db.execute
 q('create table est(version int,id int,year int,value int,primary key(version,id,year))')
 db.executemany('insert into est values(?,?,?,?)',[(y,int(r['LocID']),int(r['year']),int(r[k]))for r in table('births')for k,y in [('births22',2022),('births24',2024)]if r[k]])
 a=table('annual');assert len(a)==146
 for row in a:
  x=q('select sum(case when id=900 then value when id in (156,356) then -value else 0 end),sum(case when id not in (156,356,900)then value else 0 end),count(*) from est where version=? and year=?',(row['edition'],row['year'])).fetchone()
  assert x==(int(row['other']),int(row['direct']),238)
 pairs=table('pairs')
 assert len(pairs)==sum(max(0,ver-max(2015,y+1))for ver in [2022,2024]for y in range(2000,2021))
 for r in pairs:
  x=dict(q('select a.id,b.value-a.value from est a inner join est b on a.id=b.id and a.version=b.version where a.version=? and a.year=? and b.year=?',(r['edition'],r['start'],r['end'])))
  w=x.pop(900);gross=sum(-v for v in x.values()if v<0);up=sum(v for v in x.values()if v>0)
  assert (gross,up,w)==tuple(int(r[k])for k in ['gross_down','gross_up','world'])
  c=x.pop(156);i=x.pop(356)
  assert sum(x.values())==int(r['direct']) and w-c-i==int(r['other'])
  if w:assert abs((c+i)/w-float(r['net_share']))<1e-9
 rows=table('drivers');assert len(rows)==237
 for r in rows:
  b,a=[q('select sum(case year when 2012 then -value else value end) from est where id=? and year in (2012,2021) and version=?',(r['code'],y)).fetchone()[0] for y in [2022,2024]]
  assert a-b==int(r['revision']) and a==int(r['new_change'])and b==int(r['old_change'])
 for r in table('sensitivity'):
  v,t,n=[int(r[k])for k in ['edition','end','span']]
  y=list(q("select year,sum(case when id=900 then value else 0 end),sum(case when id=900 then value else -value end) from est where version=? and year<=? and id in(900,156,356) group by year order by year",(v,t)))
  for k,p,d in [(1,'global_peak','world'),(2,'other_peak','other_from_peak')]:
   sm=[(sum(s[k]for s in y[i:i+n]),y[i+n-1][0])for i in range(len(y)+1-n)]
   assert max(sm)[1]==int(r[p]) and abs((sm[-1][0]-max(sm)[0])/n-float(r[d]))<.00051
 print('Checked',146,'annual records,',len(pairs),'date pairs, 237 revisions and all smoothing windows')
 if '--raw'in sys.argv:
  for file,year,sha in [('archive.csv',2022,'bd1e265873ed4cdcb83d9e508654764812ff5b31aa0fba3b93a384f51475c61b'),('un.csv.gz',2024,'286ac36bb1415e2e1ade03acfef0a29f0e4c087e2f78e38c48f50c5df89082bc')]:
   assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==sha
   with gzip.open(file,'rt',encoding='utf-8-sig')as f:
    h=csv.reader(f);names=next(h)
    inds=[names.index(k)for k in ['LocTypeName','LocID','Time','Births']]
    rows=[]
    for line in h:
     kind,k,t,value=[line[i]for i in inds]
     if kind in ['World','Country/Area'] and int(t)<year:rows.append((int(k),int(t),round(float(value)*1000)))
    assert sorted(rows)==q('select id,year,value from est where version=? order by id,year',(year,)).fetchall()
    print(year,len(rows),'rows checked directly')
if __name__=='__main__':check()
