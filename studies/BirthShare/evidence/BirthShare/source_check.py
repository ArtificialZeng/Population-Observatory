"""Extract world, countries and areas from unmodified UN fertility-by-age archives."""
from pathlib import Path
from hashlib import sha256
from decimal import Decimal as D
import io,csv,gzip,zipfile,sys,tempfile,subprocess
def hashfile(path):
 h=sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def unpack(path,d,version):
 src='WPP'+version+'_Fertility_by_Age5.csv'
 if version=='2022':
  z=zipfile.ZipFile(path);rd=z.open(src)
 else:rd=gzip.open(path,'rb')
 yrs=range(1950,2022 if version=='2022' else 2024)
 names={};rows=set();counts={};odd=set()
 with io.TextIOWrapper(rd,encoding='utf-8-sig',newline='')as source,(d/('fertility'+version[-2:]+'.csv')).open('w',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['id','year','age','Births','ASFR'])
  for r in csv.DictReader(source):
   if r['Variant']!='Medium' or r['LocTypeName']not in ('Country/Area','World')or int(r['Time'])not in yrs:continue
   y=int(r['Time']);i=int(r['LocID']);a=int(r['AgeGrpStart']);key=i,y,a
   assert key not in rows and int(r['AgeGrpSpan'])==5 and a in range(10,51,5)
   rows.add(key)
   assert names.setdefault(i,r['Location'])==r['Location']
   b=D(r['Births'])*1000
   if b!=int(b):odd.add((y,i))
   counts[y,a]=counts.get((y,a),D(0))+(1 if i==900 else -1)*b
   w.writerow([i,y,a,r['Births'],r['ASFR']])
 assert len(rows)==len(yrs)*9*len(names)
 print(version,len(names),len(rows),max(map(abs,counts.values())),len(odd),flush=True)
 with (d/('locations'+version[-2:]+'.csv')).open('w',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['id','location']);w.writerows(sorted(names.items()))
if __name__=='__main__':
 with tempfile.TemporaryDirectory()as tmp:
  d=Path(tmp)
  for x in csv.DictReader(open('sources.csv')):
   ver=x['release'];p=Path(sys.argv[1])/x['file'] if len(sys.argv)>1 and sys.argv[1]!='--fetch' else d/x['file']
   if sys.argv[1:]==['--fetch']:
    assert x['url'].startswith(('https://snapshots.owid.io/','https://population.un.org/'))
    subprocess.run(['curl','-fsSL','--retry','2','--max-time','600',x['url'],'-o',str(p)],check=True)
   assert hashfile(p)==x['sha256'],p
   unpack(p,d,ver)
   for k in ('fertility','locations'):
    f=Path(k+ver[-2:]+'.csv');assert hashfile(d/f)==hashfile(f)
  print('Two releases, all four extracts verified.')
