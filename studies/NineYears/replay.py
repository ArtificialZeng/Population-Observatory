"""Reconcile revisions using exact counts for all decisions. Python standard library."""
from collections import Counter,defaultdict
from itertools import groupby
import csv
def read(n):
 with open(n+'.csv',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def write(n,h,data):
 with open(n+'.csv','w',encoding='utf-8',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(h.split());w.writerows(data)
def main():
 allrows=read('matched');ids=sorted({r['id']for r in allrows}-{'900'},key=int);assert len(ids)==236 and '336'not in ids
 outcomes=[];series=[];moves=[];methods=[];local=[];histories=[];full=[]
 for month in ('january','july'):
  panel={(int(r['year']),r['id']):[int(r[v])for v in ('children22','children24')]for r in allrows if r['month']==month}
  assert len(panel)==72*237
  years=range(1955,2022)
  totals={};flags={}
  for y in years:
   for e in (0,1):
    start={i:panel[y-5,i][e]for i in ids};end={i:panel[y,i][e]for i in ids}
    flag={i for i in ids if start[i]>end[i]}
    num=sum(end[i]for i in flag);den=sum(end.values());assert abs(den-panel[y,'900'][e])<1000
    totals[e,y]=(num,den);flags[e,y]=flag
    for cutoff in [0,5,10,20,50]:
     selected={i for i in ids if 1000*(start[i]-end[i])>cutoff*start[i]}
     num0=sum(end[i]for i in selected);den0=sum(start.values());before=sum(start[i]for i in selected)
     methods.append([month,2022+2*e,y,cutoff/10,len(selected),num0,den,num0/den,before/den0,int(num0*2>den)])
   n0,d0=totals[0,y];n1,d1=totals[1,y];f0=flags[0,y];f1=flags[1,y]
   series.append([month,y,len(f0),n0,d0,n0/d0,len(f1),n1,d1,n1/d1,int((n0*2>d0)!=(n1*2>d1)),len(f1-f0),len(f0-f1),sum(panel[y,i][1]for i in f0)/d1,sum(panel[y,i][0]for i in f1)/d0])
   if (n0*2>d0)!=(n1*2>d1):
    for i in ids:
     s0,s1=panel[y-5,i];z0,z1=panel[y,i]
     local.append([month,y,i,s0,z0,z0-s0,s1,z1,z1-s1,int(i in f0),int(i in f1)])
  def above(v):return [y for y in years if v[y][0]*2>v[y][1]]
  def first(x):return x[0]if x else ''
  for e in (0,1):
   base=above({y:totals[e,y]for y in years});vs=2022+2*e
   for i in ids:
    new={};flips=[]
    for y in years:
     n,d=totals[e,y];old=panel[y,i][e];other=panel[y,i][1-e]
     a=n-old*(i in flags[e,y])+other*(i in flags[1-e,y]);b=d-old+other
     new[y]=(a,b)
     changed=(n*2>d)!=(a*2>b)
     if changed:
      moves.append([month,vs,y,i,n,d,n/d,a,b,a/b])
      flips.append(y)
     if (month,y)in [('july',2012),('january',2021)]:outcomes.append([month,vs,y,i,n/d,a/b,int(changed)])
    rep=above(new)
    histories.append([month,vs,i,first(base),first(rep),int(first(base)!=first(rep)),'+'.join(map(str,flips)),'+'.join(map(str,rep))])
    if flips:print(month,vs,i,base,rep,flips)
 write('timelines','date year areas22 num22 total22 share22 areas24 num24 total24 share24 different enter exit flag22_weight24 flag24_weight22',series)
 write('histories','date baseline id first_base first_swap moved changed_years above_after',histories)
 write('crossings','date baseline year id before_n before_d before after_n after_d after',moves)
 write('single_changes','date baseline year id before after flip',outcomes)
 write('details','date year id start22 end22 change22 start24 end24 change24 flag22 flag24',local)
 write('cutoffs','date version year threshold_pct count members total end_share start_share majority',methods)
if __name__=='__main__':main()
