"""Optional rebuild from hash-pinned original downloads. No projections enter the matched comparisons."""
from replay import *
from decimal import Decimal
from pathlib import Path
import gzip,hashlib
from zipfile import ZipFile
from io import TextIOWrapper
def persons(x):
 v=Decimal(x)*1000
 assert v==int(v)
 return int(v)
def rows(z,name):return csv.DictReader(TextIOWrapper(z.open('WPP2022_'+name+'.csv'),encoding='utf-8-sig'))
def main():
 for t in read('sources'):
  d=hashlib.sha256()
  with open(t['filename'],'rb')as f:
   for b in iter(lambda:f.read(1<<20),b''):d.update(b)
  assert d.hexdigest()==t['sha256'],t['filename']
 ids=sorted([r['LocID']for r in read('locations')if r['LocID']!='900'],key=int)+['900']
 assert len(ids)==238
 valid=set(ids)-{'336'};years=range(1950,2022)
 all22=Counter();kids22=Counter()
 for f in ['popM.txt','popF.txt']:
  check=Counter()
  with open(f)as s:
   for t in csv.DictReader(s,delimiter='\t'):
    i=t['country_code']
    if i not in valid:continue
    age=int(t['age'].rstrip('+'));check[i]+=1
    for y in years:
     k='january',y,i;v=persons(t[str(y-1)])
     all22[k]+=v
     if age<15:kids22[k]+=v
  assert set(check)==valid and set(check.values())=={101}
 with ZipFile('un_wpp.zip')as z:
  check=Counter()
  for t in rows(z,'PopulationBySingleAgeSex_Medium_1950-2021'):
   i=t['LocID'];y=int(t['Time'])
   if i not in valid:continue
   assert y in years and t['Variant']=='Medium'
   k='july',y,i;v=persons(t['PopTotal']);all22[k]+=v;check[k]+=1
   if int(t['AgeGrpStart'])<15:kids22[k]+=v
  assert len(check)==237*72 and set(check.values())=={101}
  formal={}
  for t in rows(z,'Demographic_Indicators_Medium'):
   i=t['LocID'];y=int(t['Time'])
   if i not in valid or y not in years:continue
   for m,s in [('january','Jan'),('july','July')]:formal[m,y,i]=persons(t['TPopulation1'+s])
 assert len(formal)==len(all22)==237*72*2
 all24=Counter();kids24=Counter();single=Counter()
 for month in ['january','july']:
  for mode in ('group','single'):
   file=month+'.gz'if mode=='group'else month[:3]+'24.gz'
   check=Counter()
   with gzip.open(file,'rt',encoding='utf-8-sig')as s:
    for t in csv.DictReader(s):
     i=t['LocID'];y=int(t['Time'])
     if i not in ids or y>2023 or t['Variant']!='Medium':continue
     k=month,y,i;age=int(t['AgeGrpStart']);v=persons(t['PopTotal']);check[k]+=1
     if mode=='group':
      all24[k]+=v
      if age<15:kids24[k]+=v
     elif age<15:single[k]+=v
   assert len(check)==238*74 and set(check.values())==({21}if mode=='group'else{101})
 z=[(m,y,i)for m in ['january','july']for y in range(1950,2024)for i in ids]
 write('pop24','month year id children population',[[*k,kids24[k],all24[k]]for k in z])
 write('matched','month year id children22 children24',[[*k,kids22[k],kids24[k]]for k in z if k in formal])
 write('source_check','month year id sum22 total22 single24',[[*k,all22[k],formal[k],single[k]]for k in z if k in formal])
if __name__=='__main__':main()
