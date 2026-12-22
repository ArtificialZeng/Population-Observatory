"""Two dates, four ages and four intervals. Use exact integer counts until division."""
import csv
def read(p):return list(csv.DictReader(open(p+'.csv')))
def write(p,fields,rows):
 with open(p+'.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(fields.split());w.writerows(rows)
def main():
 names={r['LocID']:r['location']for r in read('locations')};ids=sorted(set(names)-{'900'},key=int)
 assert len(ids)==237
 pop={(r['period'],int(r['year']),r['id']):tuple(int(r[k])for k in ['a0','a5','a10','a15'])for r in read('cohorts')}
 assert len(pop)==35224
 trend=[];check=[];regions=[];leave=[];cuts=[]
 for key in ['january','july']:
  for age in [5,10,15,20]:
   p={(y,i):sum(t[:age//5])for (k,y,i),t in pop.items()if k==key}
   for lag in [1,3,5,10]:
    for y in range(1950+lag,2024):
     old={i:p[y-lag,i]for i in ids};cur={i:p[y,i]for i in ids};down={i for i in ids if cur[i]<old[i]}
     total=sum(cur.values());start=sum(old.values());n=sum(cur[i]for i in down);before=sum(old[i]for i in down)
     assert abs(total-p[y,'900'])<1000
     trend.append([key,age,lag,y,len(down),n,total,n/total,before/start,p[y,'900']-p[y-lag,'900'],total-start,n-before,total-start-(n-before)])
     if age!=15 or lag!=5 or y!=2023:continue
     for i in ids:
      regions.append([key,i,old[i],cur[i],cur[i]-old[i],int(i in down)])
     for excluded in [[i]for i in ids]+[['156','356']]:
      d=total-sum(cur[i]for i in excluded);v=n-sum(cur[i]for i in excluded if i in down)
      leave.append([key,'+'.join(excluded),v,d,v/d])
     for cutoff in [0,1,2,5,10]:
      flagged={i for i in ids if (old[i]-cur[i])*100>cutoff*old[i]};count=sum(cur[i]for i in flagged)
      cuts.append([key,cutoff,len(flagged),count,count/total])
 write('trend','date under span year declining children total share start_share world_change panel_change loss gain',trend)
 write('regions','date id start end change declining',regions)
 write('exclusions','date excluded children total share',leave)
 write('thresholds','date percent declining children share',cuts)
 for key in ['january','july']:
  for age in [5,10,15,20]:
   for lag in [1,3,5,10]:
    a=[t for t in trend if t[:3]==[key,age,lag]]
    f=next((t[3]for t in a if t[7]>.5),'')
    check.append([key,age,lag,f,*a[-1][4:10]])
    if age==15 or lag==5:print(key,age,lag,f,round(a[-1][7],5),a[-1][-3:])
  print('excluded',[(t[1],round(t[4],4))for t in leave if t[0]==key and t[4]<.5])
 write('summary','date under span first year2023_declining children total share start_share world_change',check)
if __name__=='__main__':main()
