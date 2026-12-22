"""Audit IGME label, overlapping periods and age-specific population checks."""
from series import rows
a={r['TIME_PERIOD']:r for r in rows('under5')}
b=[r for r in rows('global')if r['INDICATOR']=='CME_TMY0T4'and r['REF_AREA']=='WORLD'and r['SEX']=='_T'and r['WEALTH_QUINTILE']=='_T']
assert len(a)==len(b)==45
for r in b:
 assert r['Indicator']=='Under-five deaths'and r['Unit of measure']=='Number of deaths'
 for k in ('OBS_VALUE','LOWER_BOUND','UPPER_BOUND'):assert a[r['TIME_PERIOD']][k]==r[k]
r={(int(t['year']),int(t['age'])):float(t['per1000'])for t in rows('rates')if t['sex']=='total'}
assert all(r[2010,i]>r[2023,i]>r[2019,i]for i in (90,95,100))
print('45 UN IGME labels and value triples checked. All three age ratios lie between 2010 and 2019 levels.')
