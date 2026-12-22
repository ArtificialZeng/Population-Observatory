"""Recreate the exact 237 areas and World rows. Both downloads are gzip files."""
from decimal import Decimal
from pathlib import Path
import hashlib,gzip,csv
from shift import names,load
from collections import defaultdict
sources=[(2022,'archive.csv','bd1e265873ed4cdcb83d9e508654764812ff5b31aa0fba3b93a384f51475c61b',Path('archive.url').read_text().strip()),(2024,'un.csv.gz','286ac36bb1415e2e1ade03acfef0a29f0e4c087e2f78e38c48f50c5df89082bc','https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Demographic_Indicators_Medium.csv.gz')]
def check():
 seen=defaultdict(dict)
 for v,file,sha,url in sources:
  assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==sha,('changed input',url)
  with gzip.open(file,'rt',encoding='utf-8-sig')as f:
   for r in csv.DictReader(f):
    if r['LocTypeName'] not in ('World','Country/Area')or int(r['Time'])>=v:continue
    n=int(r['LocID']);t=int(r['Time']);value=Decimal(r['Births'])*1000
    assert value==int(value) and v not in seen[n,t]
    if v==2024:assert names[n]==r['Location']
    seen[n,t][v]=int(value)
 expected=[[str(k),str(t),str(x.get(2022,'')),str(x[2024])]for (k,t),x in sorted(seen.items())]
 with open('births.csv')as f:assert list(csv.reader(f))[1:]==expected
 print('All source records match')
if __name__=='__main__':check()
