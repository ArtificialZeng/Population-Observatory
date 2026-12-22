"""Extract only historical World estimates from the UN's other two tables."""
from pathlib import Path
import csv,gzip,hashlib
from decimal import Decimal
def value(s):
 n=Decimal(s)*1000
 assert n==int(n)
 return int(n)
def source(file,digest):
 assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest
 with gzip.open(file,'rt',encoding='utf-8-sig')as f:
  for r in csv.DictReader(f):
   if r['LocID']=='900'and r['Variant']=='Medium'and int(r['Time'])<=2023:yield r
with open('indicator.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['year','total','under5','infants'])
 for r in source('un.csv.gz','286ac36bb1415e2e1ade03acfef0a29f0e4c087e2f78e38c48f50c5df89082bc'):
  w.writerow([r['Time'],*[value(r[k])for k in ['Deaths','Under5Deaths','InfantDeaths']]])
with open('population.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['year','age','male','female','population'])
 for r in source('mid.csv.gz','a04d7d1486a5eb2832cc812d599448f0a71e8ac9e1e7e6fa4066673d6a2487cd'):
  w.writerow([r['Time'],r['AgeGrpStart'],*[value(r[k])for k in ['PopMale','PopFemale','PopTotal']]])
