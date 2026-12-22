"""Independent arithmetic check on published tables. Run after rebuild.py. Python 3.9+."""
from decimal import Decimal as D
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import csv,math,sys

def read(name):
    with open(name+'.csv',encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
def check(x,y,p=6):
    assert abs(float(x)-y)<0.501*10**(-p), (x,y,p)
def sgn(x):
    return (x>0)-(x<0)
def change(a,b):
    return b[0]*a[1]-a[0]*b[1]
def frac(a):
    return a[0]/a[1]
def diff(a,b):
    return frac(b)-frac(a)
def minus(a,b):
    return (a[0]-b[0],a[1]-b[1])
Y=range(1950,2024)
W,C=900,156
T,U=2018,2023
ages=range(10,51,5)
book={}; rates={}
for v in [22,24]:
    years=range(1950,2000+v)
    rec=defaultdict(dict)
    for r in read('fertility'+str(v)):
        i,y,k=map(int,[r['id'],r['year'],r['age']])
        n=1000*D(r['Births'])
        assert n==int(n) and n>=0 and k in ages and k not in rec[i,y] and y in years
        rec[i,y][k]=int(n)
        if i==W: rates[v,y,k]=float(r['ASFR'])
    regions=sorted({i for i,y in rec if i!=W})
    assert len(regions)==(237 if v==24 else 236)
    assert all(len(row)==9 for row in rec.values())
    for y in years:
        for k in ages:
            assert sum(rec[i,y][k] for i in regions)==rec[W,y][k]
    book[v]=rec
def pair(y,i=W,band=(15,),v=24):
    a=book[v][i,y]
    return (sum(a[k] for k in band),sum(a.values()))
def vals(y,v):
    a=pair(y,v=v)
    return a[0],rates[v,y,15],frac(a),frac(minus(a,pair(y,C,v=v)))
for r in read('ratefall_annual'):
    y=int(r['year']); n,t=pair(y)
    check(r['world_total_births_k'],t/1000,4)
    check(r['births_15_19_k'],n/1000,4)
    check(r['asfr_15_19_per_1000'],rates[24,y,15],4)
    check(r['share_15_19_pct'],100*n/t)
def triple(v,a,b):
    n,r,p,e=vals(a,v); N,R,P,E=vals(b,v)
    return N-n,R-r,100*(P-p),100*(E-e)
for r in read('ratefall_windows'):
    a,b=int(r['start_year']),int(r['end_year'])
    n,f,p,_=triple(24,a,b)
    check(r['d_births_15_19_k'],n/1000,4);check(r['d_asfr_15_19'],f,4);check(r['d_share_15_19_pp'],p)
    assert (r['hit_15_19_minus_minus_plus']=='YES')==(n<0 and f<0 and p>0)
assert len(list(read('ratefall_windows')))==390
cases=defaultdict(set)
for r in read('agevintages_windows'):
    a,b=int(r['start_year']),int(r['end_year'])
    for v in (22,24):
        n,f,p,e=triple(v,a,b)
        key='wpp'+str(v)+'_d_'
        check(r[key+'births_k'],n/1000,4);check(r[key+'asfr'],f,4)
        check(r[key+'share_pp'],p);check(r['wpp'+str(v)+'_d_ex156_share_pp'],e)
        if n<0 and f<0 and p>0: cases[v].add((a,b))
assert len(list(read('agevintages_windows')))==2556
assert (len(cases[22]),len(cases[24]),len(cases[22]&cases[24]))==(82,97,68)
print('Two releases and all 2556 common windows checked',triple(22,2018,2021),triple(24,2018,2021))
for k in [3,5]:
    def pool(end):
        return tuple(map(sum,zip(*(pair(y) for y in range(end-k+1,end+1)))))
    res=100*diff(pool(U-k),pool(U))
    check(next(read('peakshift_windows'))['adj%d_delta_pp'%k],res)
    print(k,'year pools',res)
print('World share rose to 2023 compared to', [y for y in Y if change(pair(y),pair(U))>0])
print('Lowest share and lowest rate',min(Y,key=lambda y:frac(pair(y))),min(Y,key=lambda y:rates[24,y,15]))
for band,metric in [((15,),'age_15_19'),((10,15),'age_10_19')]:
    base,end=pair(T,W,band),pair(U,W,band)
    a={i:pair(T,i,band) for i in regions}; b={i:pair(U,i,band) for i in regions}
    first=[];second=[];within=weight=0
    single=[r for r in read('worldweight_region_counterfactuals') if r['metric']==metric]
    assert len(single)==237
    for row in single:
        i=int(row['region_id']);x,y=a[i],b[i]
        q0,q1=minus(base,x),minus(end,y)
        if change(q0,q1)<0:first.append(i)
        check(row['loo_delta'],diff(q0,q1),8)
        if not x[1] and not y[1]: continue
        wt0=x[1]/base[1];wt1=y[1]/end[1];p0,p1=frac(x),frac(y)
        within+=(wt0+wt1)*(p1-p0)/2;weight+=(wt1-wt0)*(p0+p1)/2
        for mode,n,t in [('all',x[0],x[1]),('tot',p1*x[1],x[1]),('p',p0*y[1],y[1])]:
            check(row['b23_'+mode+'_to_18_delta'],diff(base,(q1[0]+n,q1[1]+t)),8)
    assert first==[C]
    for i,j in combinations(regions,2):
        if change(minus(minus(base,a[i]),a[j]),minus(minus(end,b[i]),b[j]))<0:second.append((i,j))
    assert all(C in k for k in second)
    print(metric,'flips',first,len(second),'of 27966 pairs, no flips without 156')
    print('Exceptions with 156', [i for i in regions if i!=C and tuple(sorted((i,C))) not in second])
    row=next(r for r in read('worldweight_summary')if r['metric']==metric)
    check(row['kitagawa_within'],within,8);check(row['kitagawa_share'],weight,8)
    check(diff(base,end),within+weight,12)
    print(metric,100*within,100*weight,100*diff(base,end))
    for row in read('denombreak_summary'):
        if row['age_group']!=metric:continue
        t0,t1=map(int,row['interval'].split('-'))
        x,y=pair(t0,C,band),pair(t1,C,band)
        goal=frac(pair(t0,W,band));rest=minus(pair(t1,W,band),y)
        for name,raw in [('start',x),('end',y)]:
            star=(rest[0]-goal*rest[1])/(goal-frac(raw))
            check(row['r156_'+name+'_share_Tstar'],star/1000,3)
    for row in read('localtotals_sensitivity'):
        if row['metric']!=metric:continue
        sc=row['scenario']; points=[]
        for y,n in [(T,15230000),(U,9020000)]:
            g=pair(y,W,band); x=pair(y,C,band); rest=minus(g,x)
            if 'both' in sc or str(y) in sc:
                numerator=n*frac(x) if sc.startswith('scale') else x[0]
                g=(rest[0]+numerator,rest[1]+n)
            points.append(g)
        check(row['delta_pp'],diff(*points)*100,4)
    row=next(r for r in read('localtotals_two_group_decomp') if r['metric']==metric)
    q0,q1=minus(base,a[C]),minus(end,b[C])
    w0,w1=a[C][1]/base[1],b[C][1]/end[1]
    carry=100*(w1-w0)*(frac(a[C])+frac(b[C])-frac(q0)-frac(q1))/2
    check(row['china_weight_shift_pp'],carry,4)
    print('Two groups',metric,w0,w1,carry)
for name in ['cohortmatrix_45bands','cohortmatrix_9ages']:
    for row in read(name):
        t,u=map(int,row['window'].split('-'))
        j,k=map(int,row['age_band'].split('-'));band=range(j,k+1,5)
        left,right=pair(t,W,band),pair(u,W,band)
        dp=change(left,right)
        check(row['delta_births'],(right[0]-left[0])/1000,3)
        check(row['delta_share_pp'],100*diff(left,right))
        if 'delta_asfr' in row:check(row['delta_asfr'],rates[24,u,j]-rates[24,t,j],3)
        flips=[i for i in regions if dp*change(minus(left,pair(t,i,band)),minus(right,pair(u,i,band)))<0]
        assert len(flips)==int(row['n_flippers']),(name,j,k,flips,row)
print('All age-band comparisons passed')
for r in read('nationflip_end2023_156'):
    band=(15,) if r['metric']=='age_15_19' else (10,15)
    t=int(r['start_year']);left,right=pair(t,W,band),pair(U,W,band)
    flips=[i for i in regions if change(left,right)*change(minus(left,pair(t,i,band)),minus(right,pair(U,i,band)))<0]
    assert len(flips)==int(r['all_flip_count'])
    assert (C in flips)==(r['flip_156']=='YES')
print('All 146 endpoint rows passed')
if '--board' in sys.argv:
    with open('overview.csv','w',newline='')as h:
        out=csv.writer(h);out.writerow(['year','youth','total','rate','youth_cn','total_cn'])
        for year in reversed(Y):out.writerow([year,*pair(year),rates[24,year,15],*pair(year,C)])
    loc={int(r['id']):r['location'] for r in read('locations24')}
    with open('exclusions.csv','w',newline='')as h:
        out=csv.writer(h);out.writerow(['id','name','y18','n18','y23','n23','change'])
        def remove(i):
            return [minus(pair(y),pair(y,i)) for y in (T,U)]
        for i in sorted(regions,key=lambda i:diff(*remove(i))):
            a,b=remove(i)
            out.writerow([i,loc[i],*a,*b,100*diff(a,b)])
# Recalculate the complete exclusion certificate without using the search program.
from fractions import Fraction
import heapq
prior=0
leaves=0
for row in read('regioncert_leaves'):
    den=int(row['den']);l=int(row['l_num']);h=int(row['h_num'])
    assert prior==Fraction(l,den)<Fraction(h,den)<=1
    prior=Fraction(h,den)
    m=int(row['m_num'] or 1); n=int(row['m_den'] or 0)
    assert m>=0 and n>=0 and m+n>0
    def val(i):
        a,b=pair(T,i); c,d=pair(U,i)
        return m*(a*den-b*l)+n*(d*h-c*den)
    gains=heapq.nlargest(13,[-val(i) for i in regions if i!=C]+[0]*13)
    bound=val(W)+sum(gains)
    assert bound<0 and Fraction(bound,den*(n or 1))==Fraction(int(row['ub_exact_num']),int(row['ub_exact_den'])),(row,bound)
    leaves+=1
assert prior==1 and leaves==186
a=pair(T);b=pair(U);lost=set()
for row in read('weightbounds_witness'):
    i=int(row['removed_id'])
    assert i in regions and i!=C and i not in lost
    lost.add(i)
    a=minus(a,pair(T,i));b=minus(b,pair(U,i))
    assert change(a,b)==int(row['exact_cross_prod'])
assert len(lost)==14 and change(a,b)<0
print('All',leaves,'intervals certified, 14-area reversal verified',a,b,change(a,b),100*diff(a,b))
