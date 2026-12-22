"""Recalculate fractions from extracted integer rows. Independently replace full histories."""
from replay import read,write
from itertools import product
from fractions import Fraction
def main():
 rows=read('matched');check=read('source_check');cols=[t['id']for t in rows if t['month']=='january'and t['year']=='1950'and t['id']!='900']
 assert len(cols)==len(set(cols))==236
 assert len(rows)==len(check)==34128
 for m in ('january','july'):
  d=[abs(int(t['sum22'])-int(t['total22']))for t in check if t['month']==m]
  print(m,'max all-age difference',max(d));assert max(d)<=(0 if m=='january' else 32)
 def key(t):return t['month'],t['year'],t['id']
 assert all(key(a)==key(b)for a,b in zip(rows,check))
 diff=[abs(int(a['children24'])-int(b['single24']))for a,b in zip(rows,check)]
 print('New grouped vs single ages, max difference',max(diff),'persons')
 tests=[];result=[];moved=[];sensitive=[]
 history={(r['date'],r['baseline'],r['id']):r for r in read('histories')}
 annual={(r['date'],r['year']):r for r in read('timelines')}
 for m in ['january','july']:
  p={(int(t['year']),t['id']):(int(t['children22']),int(t['children24']),int(u['single24']))for t,u in zip(rows,check)if t['month']==m}
  years=range(1955,2022)
  for y in years:
   sy=[p[y-5,i]for i in cols];ey=[p[y,i]for i in cols]
   totals=[]
   for j in [0,1,2]:
    pairs=[(s[j],e[j])for s,e in zip(sy,ey)]
    down=[e for s,e in pairs if e<s];pop=sum(e for s,e in pairs)
    f=Fraction(sum(down),pop);totals.append((len(down),float(f),f>Fraction(1,2)))
    if j<2:assert abs(float(f)-float(annual[m,str(y)]['share'+['22','24'][j]]))<1e-12
   tests.append([m,y,totals[1][0],totals[2][0],totals[1][1],totals[2][1],int(totals[1][2]!=totals[2][2])])
   if totals[1][2]!=totals[2][2]:sensitive.append((m,y))
   for e in [0,1]:
    orig=[b[e]for b in ey];decl=[b[e]if a[e]>b[e]else 0 for a,b in zip(sy,ey)]
    for j,i in enumerate(cols):
     other=ey[j][1-e];swap=other if sy[j][1-e]>other else 0
     x=decl.copy();x[j]=swap;t=orig.copy();t[j]=other
     if (2*sum(x)>sum(t))!=totals[e][2]:moved.append((m,str(2022+2*e),str(y),i))
     if 2*sum(x)>sum(t):result.append((m,str(2022+2*e),i,str(y)))
 for k,r in history.items():assert '+'.join(t[3]for t in result if t[:3]==k)==r['above_after']
 assert len(history)==944
 assert set(moved)=={(m,v,y,i)for v in ('2022','2024')for m,y,i in [('january','2021','608'),('july','2012','484')]}
 print('Swaps',len(history),len(moved),'single-age majority disagreements',sensitive)
 write('binning','date year groups_count singles_count groups_share singles_share flipped',tests)
 assert not sensitive
if __name__=='__main__':main()
