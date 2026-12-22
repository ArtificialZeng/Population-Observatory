"""Recount via SQLite and check the aggregate ratios, alternative release, and omissions."""
import csv,sqlite3,sys,hashlib,gzip,collections
from pathlib import Path
db=sqlite3.connect(':memory:')
def rows(n):
 with open(n+'.csv',encoding='utf-8')as f:return list(csv.DictReader(f))
def load(n,pk):
 with open(n+'.csv')as f:
  q=csv.reader(f);header=next(q)
  db.execute('create table '+n+'('+','.join('"'+k+'" integer'for k in header)+',primary key('+pk+'))')
  db.executemany('insert into '+n+' values ('+','.join('?'*len(header))+')',q)
def select(stmt,*args):return list(db.execute(stmt,args))
load('world','id,year,age');load('areas','id,year');load('population','year,age');load('indicator','year')
assert select('select count(*),min(age),max(age),min(year),max(year) from world where id=900')==[(7474,0,100,1950,2023)]
assert select('select count(*),count(distinct id),min(year),max(year) from areas')==[(17612,238,1950,2023)]
assert len(rows('counts'))==222 and len(rows('comparison'))==74
for sex,key in [('total','deaths'),('male','male'),('female','female')]:
 values=select('select year,sum(X),sum(X*(age=0)),sum(X*(age<5)),sum(X*(age<10)),sum(X*(age>=85)),sum(X*(age>=90)),sum(X*(age between 90 and 99)),sum(X*(age>=100)),sum(X*(age>=91)) from world group by year order by year'.replace('X',key))
 given=[r for r in rows('counts')if r['sex']==sex]
 assert [tuple(int(i)for i in list(r.values())[1:11])for r in given]==values
 for r in given:
  assert int(r['gap'])==int(r['over90'])-int(r['u5'])and int(r['gap99'])==int(r['nineties'])-int(r['u5'])and int(r['equalwidth'])==int(r['nineties'])-int(r['u10'])
 if sex=='total':
  assert select('select year,total,infants,under5 from indicator order by year')==[a[:4]for a in values]
  assert all(int(r['equalwidth'])<0 and int(r['over91'])<int(r['u5'])for r in given)
  base={a[0]:a for a in values}
 first=next((int(r['year'])for r in given if int(r['gap'])>0),None)
 print(sex,'first year above',first)
 assert first=={'total':2021,'male':None,'female':2017}[sex]
a={int(t['TIME_PERIOD']):t for t in rows('under5')}
assert set(a)==set(range(1980,2025))
for r in rows('comparison'):
 y=int(r['year']);b=base[y];assert (int(r['over90']),int(r['nineties']),int(r['u5']))==(b[6],b[7],b[3])
 assert int(r['gap'])==b[6]-b[3] and int(r['gap99'])==b[7]-b[3]
 if y<1980:assert not r['igme'];continue
 assert [r[k]for k in ('igme','lower','upper')]==[a[y][k]for k in ('OBS_VALUE','LOWER_BOUND','UPPER_BOUND')]
 assert (int(r['igme_gap']),int(r['igme_gap99']))==(b[6]-int(r['igme']),b[7]-int(r['igme']))
 if y>=2021:assert int(r['lower'])<b[6]<int(r['upper'])
assert [r['year']for r in rows('comparison')if r['igme_gap']and int(r['igme_gap'])>0]==['2021','2023']
assert not any(r['igme_gap99']and int(r['igme_gap99'])>0 for r in rows('comparison'))
assert select('select year,u5,a90_94+a95_99+a100 from areas where id=900 order by year')==[(y,b[3],b[6])for y,b in base.items()]
mix=select('select id,year,a90_94+a95_99+a100-u5 from areas where id<>900')
bykey={(k,y):g for k,y,g in mix}
places=rows('locations_test');assert len(set(r['id']for r in places))==237==len(places)
for r in places:
 i=int(r['id']);g=bykey[i,2023];assert int(r['gap23'])==g and int(r['gap23_without'])==base[2023][6]-base[2023][3]-g
 assert r['first_without']==next((str(y)for y,t in base.items()if t[6]-t[3]>bykey[i,y]),'')
assert sorted(int(r['id'])for r in places if int(r['gap23_without'])<0)==[156,392,840]
for r in rows('balance'):
 y=int(r['year']);got=select('select sum(u5),sum(a90_94+a95_99+a100),sum(a90_94+a95_99+a100>u5),sum(a90_94+a95_99+a100=u5),sum(a90_94+a95_99+a100<u5)from areas where year=? and id<>900',y)[0]
 assert got==tuple(int(r[f])for f in ('sum_u5','sum_over90','n_plus','n_tie','n_minus'))
assert len(rows('changes'))==48
for r in rows('changes'):
 sex=r['sex'];a=0 if r['band']=='0-4'else 90
 def cell(y,t):
  field='deaths' if sex=='total' else sex;pop='population'if sex=='total'else sex
  n=select('select sum('+field+') from world where year=? and age between ? and ?',y,t,t+4)[0][0]
  d=select('select '+pop+' from population where year=? and age=?',y,t)[0][0]
  return n,d
 p=q=o=w=0
 for t in ([0]if not a else [90,95,100]):
  x,u=cell(int(r['start']),t);z,v=cell(2023,t)
  p+=x;q+=z;o+=v*x/u;w+=u*z/v
 assert p==int(r['deaths0']) and q==int(r['deaths1'])
 assert abs((o-p+q-w)/2-float(r['size_component']))<.0051 and abs((q-o+w-p)/2-float(r['ratio_component']))<.0051
print('Verified all 74 years, 237 geographic exclusions, UN IGME values and 48 decompositions.')
if '--raw'in sys.argv:
 for r in rows('sources'):
  assert hashlib.sha256(Path(r['name']).read_bytes()).hexdigest()==r['sha256'],r['name']
 raw=collections.defaultdict(lambda:[0]*5);world={}
 with gzip.open('death.csv.gz','rt',encoding='utf-8-sig')as f:
  reader=csv.reader(f);next(reader)
  for r in reader:
   if r[7] not in ['World','Country/Area']:continue
   i,y,a=map(int,[r[1],r[12],r[15]]);n=round(float(r[19])*1000);assert r[11]=='Medium'
   if i==900:
    world[y,a]=tuple(round(float(e)*1000) for e in r[17:20])
    if a==100:assert '+'in r[14]
   raw[i,y][(a>=5)+(a>=90)+(a>=95)+(a>=100)]+=n
 entries=select('select * from areas');assert len(entries)==len(raw)
 assert all(raw[i,y]==v for i,y,*v in entries)
 assert all(world[y,a]==(u,v,w)for y,a,u,v,w in select('select year,age,male,female,deaths from world'))
 print('Raw age file matches the entire panel.')
