from calculate import read
q=read('trend');assert len(q)==8*sum(74-k for k in (1,3,5,10))
p=read('regions');assert len(p)==474
for d in ['january','july']:
 rows=[r for r in q if r['date']==d and r['span']=='5'and r['under']=='15']
 assert next(r['year'] for r in rows if int(r['children'])*2>int(r['total']))=='2021'
 a=rows[-1];b=[r for r in p if r['date']==d]
 assert sum(int(t['end'])for t in b if int(t['change'])<0)==int(a['children'])
 assert all(int(r['loss'])+int(r['gain'])==int(r['panel_change'])and abs(int(r['panel_change'])-int(r['world_change']))<1000 for r in rows)
 if d=='january':
  assert int(a['children'])==1121349459 and int(a['world_change'])==8468539
  assert next(r['year']for r in rows if float(r['start_share'])>.5)=='2013'
  assert next(r['declining']for r in rows if r['year']=='1996')=='69'
 else:assert int(a['children'])==1154444303 and int(a['world_change'])==471293
 assert {r['excluded']for r in read('exclusions')if r['date']==d and float(r['share'])<.5}==({'156','356','156+356'} if d=='january'else {'356','156+356'})
print('ChildShift verified')
