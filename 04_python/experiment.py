from pathlib import Path
import pandas as pd,numpy as np,sqlite3,math
root=Path(__file__).resolve().parents[1]
rng=np.random.default_rng(743)
n=12000
size=rng.choice(3,n,p=[.54,.32,.14])
variant=rng.integers(0,2,n)
w=pd.DataFrame(dict(account=np.arange(n)+1,signup=(pd.Timestamp('2026-01-01')+pd.to_timedelta(rng.integers(0,181,n),unit='D')).strftime('%Y-%m-%d'),segment=np.array(['Small','Mid-market','Enterprise'])[size],channel=rng.choice(['Organic','Search ads','Partners','Outbound'],n),arm=np.where(variant,'B Guided','A Standard')))
def draw(p):return rng.random(n)<p
imp=draw(.65+.06*size+.04*variant)
act=imp & draw(.51+.06*size+.034*variant)
masks=[('import',0,2,imp),('share',2,7,act),('subscribe',7,30,act & draw(.29+.06*size)),('ticket',0,7,draw(.078+.028*variant))]
for j in range(1,5):masks.append(('use',7*j,7*j+7,draw(.12+.65*act+.035*size-.03*j)))
e=pd.concat([pd.DataFrame(dict(account=w.account[m],event=k,day=rng.integers(a,b,m.sum()))) for k,a,b,m in masks])
db=sqlite3.connect(':memory:')
for key,df in [('events',e),('workspaces',w)]:
 df.to_sql(key,db,index=False);df.to_csv(root/"02_data/raw"/(key+'.csv'),index=False)
f=pd.read_sql((root/'03_sql/analysis.sql').read_text(),db)
assert len(f)==f.account.nunique()==n and (f.paid<=f.activated).all() and (f.activated<=f.imported).all()
f.to_csv(root/'02_data/processed/metrics.csv',index=False)
a,b=[x for _,x in f.groupby('arm')]
print(len(a),len(b),'allocation p',math.erfc(abs(len(a)-len(b))/math.sqrt(2*n)))
rows=[]
for metric in ['activated','ticket','paid','week4']:
 x,y=a[metric].mean(),b[metric].mean()
 d=y-x
 se=math.sqrt(x*(1-x)/len(a)+y*(1-y)/len(b))
 p=f[metric].mean()
 pv=math.erfc(abs(d)/math.sqrt(2*p*(1-p)*(1/len(a)+1/len(b))))
 rows.append([metric,x,y,100*d,100*(d-1.96*se),100*(d+1.96*se),pv])
results=pd.DataFrame(rows,columns=['Outcome','Standard','Guided','Lift pp','Low pp','High pp','p value'])
print(results.to_string(index=False));results.to_csv(root/'02_data/processed/results.csv',index=False)
