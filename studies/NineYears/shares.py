from replay import *
def main():
 p=read('pop24');ids=sorted({r['id']for r in p}-{'900'},key=int);assert len(ids)==237
 ys=[];cases=[];check=[]
 for month in ('january','july'):
  z={(int(r['year']),r['id']):(int(r['children']),int(r['population']))for r in p if r['month']==month}
  for y in range(1955,2024):
   counts=Counter();pop=Counter()
   for i in ids:
    c0,p0=z[y-5,i];c1,p1=z[y,i]
    k='up'if p1>p0 else ('down'if p1<p0 else 'tie')
    if c1<c0:counts[k]+=1;pop[k]+=c1
    if y==2023:cases.append([month,i,c0,c1,c1-c0,p0,p1,p1-p0,int(c1<c0 and p1>p0)])
   d=sum(z[y,i][0]for i in ids);assert abs(d-z[y,'900'][0])<1000
   ys.append([month,y,counts['up'],counts['down'],counts['tie'],pop['up'],pop['down'],pop['tie'],d,pop['up']/d,sum(pop.values())/d])
  for skip in [[],['156'],['356'],['156','356']]:
   group=set(ids)-set(skip)
   for t in [0,5,10,20,50]:
    d=sum(z[2023,i][0]for i in group)
    flagged={i for i in group if (z[2018,i][0]-z[2023,i][0])*1000>t*z[2018,i][0]and z[2023,i][1]>z[2018,i][1]}
    n=sum(z[2023,i][0]for i in flagged)
    check.append([month,'+'.join(skip)or 'none',t/10,len(flagged),n,d,n/d])
    if not skip:print(check[-1])
 write('growth','date year up down tie nup ndown ntie total divergent declined',ys)
 write('growth_examples','date id children18 children23 child_change population18 population23 pop_change divergent',cases)
 write('growth_controls','date omit threshold_pct areas members total share',check)
if __name__=='__main__':main()
