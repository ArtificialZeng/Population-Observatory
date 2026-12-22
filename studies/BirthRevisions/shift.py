"""Annual births, WPP 2022 and 2024. Use estimates through 2021 and 2023 only."""
import csv
def load(file):
 with open(file+'.csv',newline='')as f:return list(csv.DictReader(f))
def save(k,header,rows):
 with open(k+'.csv','w',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
names={int(r['LocID']):r['location']for r in load('locations')};ids=sorted(set(names)-{900});rest=[i for i in ids if i not in (156,356)]
assert len(rest)==235
d={22:{n:{}for n in names},24:{n:{}for n in names}}
for r in load('births'):
 for v,a in d.items():
  t=int(r['year']);n=int(r['LocID'])
  if t>1999+v:assert r['births'+str(v)]=='';continue
  assert t not in a[n]
  a[n][t]=int(r['births'+str(v)])
for v,a in d.items():
 for u in a.values():assert sorted(u)==list(range(1950,2000+v))
def calculate():
 rows=[];series=[];drivers=[];sensitivity=[];glist=[]
 for v,a in d.items():
  for t in a[900]:
   z=[a[n][t]for n in [900,156,356]];diff=z[0]-z[1]-z[2]
   direct=sum(a[n][t]for n in rest)
   series.append([2000+v,t,*z,diff,direct,diff-direct])
  for start in range(2000,2021):
   for end in range(max(2015,start+1),2000+v):
    delta={n:a[n][end]-a[n][start] for n in names}
    w,c,i=[delta[n]for n in [900,156,356]]
    direct=sum(delta[n]for n in rest)
    downs=[-delta[n]for n in ids if delta[n]<0];ups=[delta[n]for n in ids if delta[n]>0]
    rows.append([2000+v,start,end,w,c,i,w-c-i,direct,len(downs),len(ups),sum(downs),sum(ups),round((c+i)/w,9) if w else ''])
  for n in [1,3,5]:
   for t in ([2019,2021] if v==22 else [2019,2021,2023]):
    def agg(end,unit):return sum(a[unit][y]for y in range(end+1-n,end+1))
    def outside(end):return agg(end,900)-agg(end,156)-agg(end,356)
    years=range(1949+n,t+1)
    p=max(years,key=lambda year:agg(year,900));x=max(years,key=outside)
    w,c,i=[agg(t,k)-agg(p,k)for k in (900,156,356)]
    sensitivity.append([2000+v,t,n,p,*[round(q/n,3)for q in (w,c,i,w-c-i)],round((c+i)/w,9),x,round((outside(t)-outside(x))/n,3)])
 for n in ids:
  val=[d[v][n][t] for v in [22,24]for t in [2012,2021]]
  b,f=val[1]-val[0],val[3]-val[2]
  drivers.append([n,names[n],*val,b,f,f-b,d[24][n][2023],d[24][n][2023]-val[2]])
 drivers.sort(key=lambda r:r[8])
 s=sorted([r for r in drivers if r[0]in rest],key=lambda r:-abs(r[8]))
 for k in range(21):
  p,q=[sum(r[i]for r in s[k:])for i in (6,7)]
  glist.append([k,s[k-1][1]if k else '',p,q,q-p])
 for f,h,m in [('annual','edition year world china india other direct residual',series),('pairs','edition start end world china india other direct down up gross_down gross_up net_share',rows),('drivers','code area old_start old_end new_start new_end old_change new_change revision end_2023 change_2012_23',drivers),('sensitivity','edition end span global_peak world china india other net_share other_peak other_from_peak',sensitivity),('exclusions','removed last old new revision',glist)]:
  save(f,h,m)
 print('235 other areas. Largest revisions and after exclusions',glist[:3])
if __name__=='__main__':calculate()
