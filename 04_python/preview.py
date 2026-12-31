import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parents[1]
df=pd.read_csv(root/'02_data/processed/results.csv')
ink='#143D34'
fig=plt.figure(figsize=(12,7),facecolor='#F7F5ED')
def text(x,y,t,size=15,c=ink,bold=False):
 fig.text(x,y,t,fontsize=size,color=c,weight='bold' if bold else 'normal')
text(.055,.915,'BLOOM LABS     /     PRODUCT ANALYTICS                                     SIMULATED  •  12,000 TEAMS',14,ink,True)
text(.055,.79,'More teams activated. Would you launch?',30,ink,True)
text(.055,.715,'Guided setup vs standard setup   /   Change in percentage points with 95% confidence intervals',15)
ax=fig.add_axes([.30,.292,.51,.36],facecolor='#F7F5ED')
ax.set(xlim=(0,9),ylim=(-.5,3.5),yticks=[],xticks=range(0,10))
ax.tick_params(axis='x',length=0,labelsize=12,colors=ink)
ax.spines[:].set_visible(False)
ax.grid(axis='x',color='#D9E1D9')
for i,label in enumerate(['First-week activation','Support contact','Paid within 30 days','Active in week 4']):
 _,_,_,d,l,h,_=df.iloc[i]
 c='#AA4022' if i==1 else '#08785D'
 ax.plot([l,h],[3-i]*2,c=c,lw=4,solid_capstyle='round')
 ax.scatter([d],[3-i],s=170,color=c,zorder=5,edgecolor='white')
 text(.055,.594-i*.09,label,15,c,True)
 text(.84,.594-i*.09,f'+{d:.2f} pp',16,c,True)
fig.add_artist(plt.Rectangle((0,0),1,.19,transform=fig.transFigure,color=ink))
text(.055,.11,'Hold rollout and retest',19,'#F9CDAD',True)
text(.055,.047,'Even the low estimate for support contact (+1.64 pp) exceeds the assumed +1 pp limit.',15,'white')
fig.savefig(root/'06_dashboard_previews/Experiment.png',dpi=150)
