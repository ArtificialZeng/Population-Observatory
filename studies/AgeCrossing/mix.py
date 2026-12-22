from decimal import Decimal as D
from collections import defaultdict
import csv
pop={};dead=defaultdict(int);singles=set()
for t in csv.DictReader(open('population.csv')):
 k=int(t['year']),int(t['age']);assert k not in pop
 pop[k]=D(t['population']);assert pop[k]>0
for t in csv.DictReader(open('world.csv')):
 y,x=int(t['year']),int(t['age']);assert (y,x) not in singles
 singles.add((y,x));dead[y,x//5*5]+=D(t['deaths'])
ages=range(0,101,5)
assert set(dead)==set(pop)=={(y,x) for y in range(1950,2024)for x in ages} and len(singles)==74*101
def mix(p,r):
 d=[pop[p,x]*dead[r,x]/pop[r,x] for x in ages]
 return 100*sum(d[14:])/sum(d)
with open('age_mix.csv','w')as out:
 w=csv.writer(out,lineterminator='\n');w.writerow('start end initial_pct final_pct new_pop_old_rates old_pop_new_rates pop_effect_pp rate_effect_pp'.split())
 for y in (1950,2000,2010,2019,2022):
  a,b,c,d=mix(y,y),mix(2023,2023),mix(2023,y),mix(y,2023)
  p=((c-a)+(b-d))/2;r=((d-a)+(b-c))/2;assert abs(a+p+r-b)<D('1e-20')
  w.writerow([y,2023,*[round(t,6) for t in (a,b,c,d,p,r)]])
