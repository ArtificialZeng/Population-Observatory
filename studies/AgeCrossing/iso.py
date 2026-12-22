import gzip,csv
from places import names,save
nm=names();ref={}
with gzip.open('un.csv.gz','rt',encoding='utf-8-sig')as f:
 for r in csv.DictReader(f):
  if r['LocTypeName']=='Country/Area' and r['Time']=='2023' and r['Variant']=='Medium':ref[int(r['LocID'])]=r['ISO2_code']
assert set(nm)==set(ref)
print([(k,nm[k],a)for k,a in ref.items()if len(a)!=2])
save('iso','id code',sorted(ref.items()))
