"""Annual estimates and one-source-at-a-time comparisons. Ages are completed years."""
from places import save
from fractions import Fraction
from collections import defaultdict
import csv
def rows(n):
 with open(n+'.csv')as f:return list(csv.DictReader(f))
def make():
 w=defaultdict(dict);mid=defaultdict(dict)
 for r in rows('world'):
  assert int(r['id'])==900
  y,a=int(r['year']),int(r['age']);assert a not in w[y];w[y][a]=[int(r[k]) for k in ['deaths','female','male']]
 for r in rows('population'):
  y,a=int(r['year']),int(r['age']);assert a not in mid[y];mid[y][a]=[int(r[k]) for k in ['population','female','male']]
 assert set(w)==set(mid)==set(range(1950,2024))
 check={int(r['year']):[int(r[k])for k in ['total','under5','infants']]for r in rows('indicator')}
 other={}
 for r in rows('under5'):
  assert (r['REF_AREA'],r['INDICATOR'],r['DATA_SOURCE'],r['UNIT_MEASURE'],r['SEX'])==('WORLD','CME_TMY0T4','UN_IGME','D','_T')
  other[int(r['TIME_PERIOD'])]=[int(r[k])for k in ['OBS_VALUE','LOWER_BOUND','UPPER_BOUND']]
 yrows=[];rates=[];denom={};cells={};comb=[];cuts=[]
 for j,sex in enumerate(['total','female','male']):
  for y in sorted(w):
   assert set(w[y])==set(range(101))and set(mid[y])==set(range(0,101,5))
   d=[w[y][a][j]for a in range(101)]
   baby=sum(d[:5]);nineties=sum(d[90:100]);allold=sum(d[90:])
   yrows.append([sex,y,sum(d),d[0],baby,sum(d[:10]),sum(d[85:]),allold,nineties,d[100],sum(d[91:]),allold-baby,nineties-baby,nineties-sum(d[:10])])
   if j==0:
    m=check[y];ig,lo,hi=other.get(y,['','',''])
    comb.append([y,allold,nineties,baby,m[1],ig,lo,hi,allold-baby,allold-ig if ig else '',nineties-baby,nineties-ig if ig else '',sum(d)-m[0],baby-m[1],d[0]-m[2]])
    for a in range(80,96):
     cuts.append([y,a,sum(d[a:]),sum(d[a:])-baby,sum(d[a:])-ig if ig else ''])
   for a in [0,90,95,100]:
    n=mid[y][a][j];deaths=sum(d[a:a+5])
    denom[j,y,a]=n;cells[j,y,a]=deaths
    rates.append([sex,y,a,deaths,n,round(deaths*1000/n,6)])
 out=[]
 for j,sex in enumerate(['total','female','male']):
  for y0 in [1950,2000,2010,2015,2019,2020,2021,2022]:
   for band,ages in [('90+',[90,95,100]),('0-4',[0])]:
    x0=x1=p0=p1=s=r=pa=pb=0
    for a in ages:
     u,v=denom[j,y0,a],denom[j,2023,a];x=Fraction(cells[j,y0,a],u);z=Fraction(cells[j,2023,a],v)
     s+=(v-u)*(x+z)/2;r+=(z-x)*(v+u)/2;pa+=(v-u)*x;pb+=(v-u)*z
     x0+=u*x;x1+=v*z;p0+=u;p1+=v
    assert x1-x0==s+r
    out.append([sex,y0,2023,band,int(x0),int(x1),p0,p1,round(float(1000*x0/p0),5),round(float(1000*x1/p1),5),int(x1-x0),*[round(float(q),2) for q in (s,r,pa,pb)]])
    if j==0 and y0 in [2010,2019]:print(out[-1])
 save('counts','sex year all infant u5 u10 over85 over90 nineties over100 over91 gap gap99 equalwidth',yrows)
 save('comparison','year over90 nineties u5 indicator igme lower upper gap igme_gap gap99 igme_gap99 all_delta u5_delta infant_delta',comb)
 save('threshold','year age deaths gap igme_gap',cuts)
 save('rates','sex year age deaths population per1000',rates)
 save('changes','sex start end band deaths0 deaths1 pop0 pop1 crude0 crude1 delta size_component ratio_component size_at_old_ratio size_at_new_ratio',out)
 print('max residual',*[max(abs(v[k])for v in comb)for k in [-1,-2,-3]])
if __name__=='__main__':make()
