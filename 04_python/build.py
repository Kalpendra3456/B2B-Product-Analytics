import pandas as pd, json,uuid,base64,zlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'05_power_bi/BloomStudio'
def save(path,obj):
 p=out/path;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(obj,indent=2),encoding='utf8')
from experiment import f,results
save('BloomStudio.pbip',dict(version='1.0',artifacts=[dict(report=dict(path='BloomStudio.Report'))],settings=dict(enableAutoRecovery=True)))
save('BloomStudio.Report/definition.pbir',dict(version='1.0',datasetReference=dict(byPath=dict(path='../BloomStudio.SemanticModel'))))
save('BloomStudio.SemanticModel/definition.pbism',dict(version='1.0',settings={}))
tables=[];sections=[]
def page(name,title,df,measures,charts):
 cols=[];types=[]
 for c in df:
  t='string' if not pd.api.types.is_numeric_dtype(df[c]) else 'double'
  cols.append(dict(name=c,dataType=t,sourceColumn=c,summarizeBy='none'))
  types.append('{"'+c+'", type '+('text' if t=='string' else 'number')+'}')
 data=base64.b64encode(zlib.compress(df.to_csv(index=False).encode())[2:-4]).decode()
 expr='Table.TransformColumnTypes(Table.PromoteHeaders(Csv.Document(Binary.Decompress(Binary.FromText("'+data+'", BinaryEncoding.Base64), Compression.Deflate),[Encoding=65001,QuoteStyle=QuoteStyle.Csv])), {'+','.join(types)+'}, "en-US")'
 tables.append(dict(name=name,columns=cols,measures=[dict(name=k,expression=x,formatString=fmt) for k,(x,fmt) in measures.items()],partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]))
 visuals=[]
 def add(kind,x,y,w,h,label,fields):
  uid=uuid.uuid4().hex[:20];pos=dict(x=x,y=y,z=len(visuals)*1000,width=w,height=h,tabOrder=len(visuals)*1000)
  proj={};sel=[]
  for role,c in fields:
   ref=name+'.'+c;proj.setdefault(role,[]).append(dict(queryRef=ref))
   sel.append({'Column' if c in df else 'Measure':dict(Expression=dict(SourceRef=dict(Source='s')),Property=c),'Name':ref,'NativeReferenceName':c})
  lit=lambda v:dict(expr=dict(Literal=dict(Value=v)))
  sv=dict(visualType=kind,projections=proj,prototypeQuery=dict(Version=2,From=[dict(Name='s',Entity=name,Type=0)],Select=sel),drillFilterOtherVisuals=True,vcObjects=dict(title=[dict(properties=dict(show=lit('true'),text=lit("'"+label+"'"),fontSize=lit('13D')))],border=[dict(properties=dict(show=lit('true'),radius=lit('8D')))]))
  if kind in ['lineChart','clusteredColumnChart'] and fields[0][1]=='Month':
   sv['prototypeQuery']['OrderBy']=[dict(Direction=1,Expression=dict(Column=sel[0]['Column']))]
  if kind=='card':sv['objects']={'categoryLabels':[dict(properties=dict(show=lit('false')))]}
  cfg=dict(name=uid,layouts=[dict(id=0,position=pos)],singleVisual=sv)
  visuals.append(dict(id=len(visuals),**pos,config=json.dumps(cfg),filters='[]'))
 idx=len(sections)
 ink='#201E38';blue='#6546CE';gold='#FFE7CF';paper='#EFF0F6';white='#FFFFFF';gray='#586476'
 def l(v):return dict(expr=dict(Literal=dict(Value=v)))
 def st(x):return l("'"+x+"'")
 def col(c):return dict(solid=dict(color=st(c)))
 def obj(**kw):return [dict(properties=kw)]
 yes=l('true');no=l('false')
 def panel(bg):return dict(background=obj(show=yes,color=col(bg),transparency=l('0D')),border=obj(show=yes if bg==white else no,color=col('#DFE2ED'),radius=l('10D')))
 def put(box,sv):
  x,y,w,h=box;uid=uuid.uuid4().hex[:20];pos=dict(x=x,y=y,z=len(visuals)*1000,width=w,height=h,tabOrder=len(visuals))
  visuals.append(dict(id=len(visuals),**pos,config=json.dumps(dict(name=uid,layouts=[dict(id=0,position=pos)],singleVisual=sv)),filters='[]'))
 def txt(box,t,size,fg=ink,bg=paper):
  put(box,dict(visualType='textbox',objects=dict(general=obj(paragraphs=[dict(textRuns=[dict(value=t,textStyle=dict(fontFamily='Segoe UI Semibold',fontSize=str(size)+'pt',color=fg))])])),vcObjects=panel(bg)))
 def chart(kind,box,t,axis,*ms,bg=white,fg=ink,sz=26,accent=blue):
  fields=[('Values',m) for m in [axis,*ms]] if kind in ['tableEx','card','slicer'] else [('Category',axis)]+[('Y',m) for m in ms]
  add(kind,*box,t,fields);v=visuals[-1];q=json.loads(v['config']);a=q['singleVisual']
  vc=panel(bg);vc['title']=obj(show=yes if t else no,text=st(t),fontColor=col(fg),fontSize=l('13D'),fontFamily=st('Segoe UI Semibold'),alignment=st('center' if kind=='card' else 'left'))
  a['vcObjects']=vc
  if kind=='card':o=dict(categoryLabels=obj(show=no),labels=obj(color=col(fg),fontSize=l(str(sz)+'D'),labelDisplayUnits=l('1D')))
  elif kind=='tableEx':o=dict(columnHeaders=obj(fontColor=col(blue),fontSize=l('12D')),grid=obj(rowPadding=l('3D')),values=obj(fontSize=l('12D')))
  elif kind=='slicer':o=dict(data=obj(mode=st('Dropdown')),header=obj(show=no))
  else:
   o=dict(categoryAxis=obj(showAxisTitle=no,fontSize=l('10D')),valueAxis=obj(showAxisTitle=no),labels=obj(show=yes if len(ms)==1 else no,fontSize=l('10D')),legend=obj(position=st('Top')))
   if len(ms)==1:o['dataPoint']=obj(defaultColor=col(accent))
   else:o['dataPoint']=[dict(properties=dict(fill=col(c)),selector=dict(metadata=name+'.'+m)) for m,c in zip(ms,[blue,'#08897E','#EC9038','#735493'])]
  if kind=='tableEx' and idx==1:o['total']=[{'properties': {'totals': {'expr': {'Literal': {'Value': 'false'}}}}}]
  a['objects']=o;v['config']=json.dumps(q)
 def card(box,t,m,**opts):chart('card',box,t,m,**opts)
 mint='#E4DFFC';rust='#A44115'
 txt((0,0,1440,78),'',8,white,ink)
 txt((20,10,265,60),'Bloom  /  Studio',23,white,ink)
 for j,t in enumerate(['01    Activation','02    A/B decision','03    Retention']):
  vc=panel(blue if j==idx else ink);vc['visualLink']=obj(show=yes,type=st('PageNavigation'),navigationSection=st(ids[j]))
  put((310+j*236,18,230,48),dict(visualType='actionButton',vcObjects=vc,objects=dict(icon=[dict(properties=dict(shapeType=st('blank')),selector=dict(id='default'))],text=[dict(properties=dict(show=yes)),dict(selector=dict(id='default'),properties=dict(text=st(t),fontColor=col(white),fontSize=l('13D'),bold=yes))],outline=obj(show=no))))
 txt((1050,23,374,45),'B2B SaaS    /    Simulated    /    H1 2026',13,mint,ink)
 txt((20,91,810,65),['Activation funnel','Guided onboarding   /   A vs B','Retention by signup cohort'][idx],29)
 if idx!=1:
  chart('slicer',(855,86,268,74),'Company size','segment')
  chart('slicer',(1135,86,280,74),'Acquisition','channel')
 if idx==0:
  for i,(t,m) in enumerate([('Workspaces','Teams'),('Imported in 7 days','Import rate'),('Shared in 7 days','Activation'),('Paid in 30 days','Conversion')]):
   card((24+i*351,172,338,113),t,m,bg=[ink,white,blue,white][i],fg=white if i in [0,2] else ink,sz=30)
  chart('lineChart',(24,300,806,262),'Conversion by signup month   /   2026','Month','Activation','Conversion')
  chart('clusteredBarChart',(844,300,571,262),'First-week sharing by channel','channel','Activation',accent='#087E74')
  chart('tableEx',(24,576,806,215),'Team size and conversion','segment','Teams','Imports','Shares','Subscribers','Conversion')
  card((844,576,280,215),'No share after import','Lost',bg=mint,sz=33)
  card((1136,576,279,215),'Share after import','Next step',bg=ink,fg=white,sz=33)
 elif idx==1:
  txt((861,103,546,48),'12,000 teams    /    6,022 standard   +   5,978 guided',15,blue)
  for i,(t,m) in enumerate([('Activation','Primary lift'),('Paid in 30 days','Paid lift'),('Active in week 4','Retention lift'),('Support contact','Support lift')]):
   card((24+i*351,159,338,118),t+'   /   pp',m,bg=[blue,white,white,gold][i],fg=white if not i else rust if i==3 else ink,sz=32)
  chart('clusteredBarChart',(24,290,650,270),'Workspace rates   /   A standard vs B guided','Outcome','A standard','B guided')
  chart('tableEx',(687,290,728,270),'Difference in percentage points   /   95% interval','Outcome','Change pp','Low 95%','High 95%','P-value')
  txt((24,573,877,153),'Hold rollout and retest\n\nMore teams shared a project, but the increase in teams contacting support exceeded the assumed 1 pp limit. Even the low estimate was +1.64 pp.',16,white,ink)
  txt((914,573,501,153),'Experiment design\n\nRandomized by workspace. Split check p = 0.688. Paid and week 4 results are exploratory.',15,ink,mint)
  txt((24,739,1391,51),'First week    /    Activation means sharing a project. Support contact means opening at least one ticket.    /    pp = percentage points',13,ink)
 else:
  chart('lineChart',(24,176,851,276),'Weekly activity by onboarding experience','Window','Standard setup','Guided setup')
  card((889,176,256,131),'Active in week 4','W4',bg=blue,fg=white,sz=32)
  card((1158,176,257,131),'Active teams','Active teams W4',sz=32)
  card((889,320,256,132),'Week 1 to 4   /   pp','Shift',bg=mint,sz=32)
  card((1158,320,257,132),'Inactive in week 4','Dormant',bg=ink,fg=white,sz=32)
  chart('tableEx',(24,466,657,274),'Activity by signup month','cohort','Signups','W1','W2','W3','W4')
  chart('clusteredColumnChart',(695,466,720,274),'Week 4 activity by acquisition channel','channel','W4',accent='#087E74')
  txt((24,747,1391,52),'Each week counts teams with at least one use event. Week 1 covers days 7-13 after signup and week 4 covers days 28-34.',13,ink)
 sections.append(dict(id=idx,name=ids[idx],displayName=title,ordinal=idx,width=1440,height=810,displayOption=1,filters='[]',config=json.dumps(dict(objects=dict(background=obj(color=col(paper),transparency=l('0D'))))),visualContainers=visuals))
ids=['ReportSection'+uuid.uuid4().hex[:16] for _ in range(3)]
N='#,0';P='0.00%';L='+0.00;-0.00;0.00'
f['Month']=f.cohort.str[-2:]
page('Funnel','Activation',f[['Month','account','segment','channel','imported','activated','paid']],{
'Teams':('COUNTROWS(Funnel)',N),'Import rate':('AVERAGE(Funnel[imported])',P),'Activation':('AVERAGE(Funnel[activated])',P),'Conversion':('AVERAGE(Funnel[paid])',P),
'Imports':('SUM(Funnel[imported])',N),'Shares':('SUM(Funnel[activated])',N),'Subscribers':('SUM(Funnel[paid])',N),'Lost':('[Imports]-[Shares]',N),'Next step':('DIVIDE([Shares],[Imports])',P),'Friction':('FORMAT(SUM(Funnel[imported])-SUM(Funnel[activated]),"#,0") & " teams imported data but did not share a project in the first week."','')},[])
results.Outcome=['Activation','Support contact','Paid in 30 days','Active in week 4']
page('Trial','A-B decision',results,{
'A standard':('IF(HASONEVALUE(Trial[Outcome]),MAX(Trial[Standard]))',P),'B guided':('IF(HASONEVALUE(Trial[Outcome]),MAX(Trial[Guided]))',P),'Change pp':('IF(HASONEVALUE(Trial[Outcome]),MAX(Trial[Lift pp]))',L),'Low 95%':('IF(HASONEVALUE(Trial[Outcome]),MAX(Trial[Low pp]))','0.00'),'High 95%':('IF(HASONEVALUE(Trial[Outcome]),MAX(Trial[High pp]))','0.00'),'P-value':('IF(HASONEVALUE(Trial[Outcome]),FORMAT(MAX(Trial[p value]),"0.00E+00"))',''),
 'Paid lift':('CALCULATE(MAX(Trial[Lift pp]),Trial[Outcome]="Paid in 30 days")',L),'Retention lift':('CALCULATE(MAX(Trial[Lift pp]),Trial[Outcome]="Active in week 4")',L),'Primary lift':('CALCULATE(MAX(Trial[Lift pp]),Trial[Outcome]="Activation")',L),'Support lift':('CALCULATE(MAX(Trial[Lift pp]),Trial[Outcome]="Support contact")',L)},[])
r=f.melt(id_vars=['account','segment','channel','arm','cohort'],value_vars=['week1','week2','week3','week4'],var_name='Window',value_name='used')
r.Window=r.Window.str.replace('week','W')
page('Cohorts','Retention',r,{'Active teams W4':('[Signups]-[Dormant]',N),'Shift':('100*([W4]-[W1])',L),'Signups':('DISTINCTCOUNT(Cohorts[account])',N),'Standard setup':('CALCULATE(AVERAGE(Cohorts[used]),Cohorts[arm]="A Standard")',P),'Guided setup':('CALCULATE(AVERAGE(Cohorts[used]),Cohorts[arm]="B Guided")',P),'Dormant':('[Signups]-CALCULATE(SUM(Cohorts[used]),Cohorts[Window]="W4")',N),**{'W'+str(j):('CALCULATE(AVERAGE(Cohorts[used]),Cohorts[Window]="W'+str(j)+'")',P) for j in range(1,5)}},[])
save('BloomStudio.SemanticModel/model.bim',dict(name='BloomStudio',compatibilityLevel=1567,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables)))
save('BloomStudio.Report/report.json',dict(**json.loads((root/'05_power_bi/base.json').read_text()),layoutOptimization=0,sections=sections))
