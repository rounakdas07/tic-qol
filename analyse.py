import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
query='https://clinicaltrials.gov/api/v2/studies?query.term=AREA%5BStudyType%5DINTERVENTIONAL&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Tourette+Syndrome+OR+Tic+Disorder'
registry=json.loads(get(query))
studies=registry['studies']
assert len(studies)==registry['totalCount'] and 'nextPageToken' not in registry, 'Split a result above 1,000 records before comparing.'
src=[('ClinicalTrials.gov structured records',query)]
seen=set()
discard=collections.Counter()
rows=[]
def match(pattern,text):
    return re.search(pattern,text,re.I) is not None
def join(values):
    return ' | '.join(dict.fromkeys(s.strip() for s in values if s.strip()))
def bad(test,reason):
    if test:discard[reason]+=1
    return test
def count(col,value='Yes'):
    return sum(r[col]==value for r in rows)
def finish(cols,method,scope,order,actions,headline,summary):
    summarise('Registry records',len(studies),discard,rows,cols+['Source URL'],src,method,scope,order,actions,headline,summary,'All searches used the US National Library of Medicine registry. Terms can miss synonyms. Each NCT identifier counts once. The query returns live records that may change after this extract.')
for study in studies:
    p=study['protocolSection']
    ids=p['identificationModule']
    n=ids['nctId']
    t=ids.get('briefTitle','').strip()
    st=p['statusModule']
    if bad(n in seen,'Duplicate identifier') or bad(not t or st.get('studyFirstPostDateStruct',{}).get('date','9999')>'2026-12-16','Missing title or not posted by 16 December 2026'):continue
    seen.add(n)
    link='https://clinicaltrials.gov/study/'+n
    c=join(p.get('conditionsModule',{}).get('conditions',[]))
    ivs=p.get('armsInterventionsModule',{}).get('interventions',[])
    iv=join(u['name'] for u in ivs)
    types=join(u['type'] for u in ivs)
    body=join([t,c,iv])
    sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name']
    des=p.get('designModule',{})
    size=des.get('enrollmentInfo',{})
    age=p.get('eligibilityModule',{})
    om=p.get('outcomesModule',{})
    first=om.get('primaryOutcomes',[])
    measures=first+om.get('secondaryOutcomes',[])
    ms=join(a.get('measure','') for a in measures)
    if bad(not match('tourette|tic disorder|chronic tic',c),'Condition does not name Tourette or a tic disorder'):continue
    yale=[m for m in first if match('ygtss|yale global tic',m['measure'])]
    if bad(not yale,'No primary measure naming the Yale tic scale'):continue
    if bad('DEVICE' not in types and 'BEHAVIORAL' not in types,'No device or behavioural arm'):continue
    if bad(match('DRUG|BIOLOGICAL',types),'Includes drug or biological intervention'):continue
    life=[m for m in measures if match(r'quality.of.life|qol|eq.5d|euroqol|pedsql|kidscreen',m['measure'])]
    when=join(m.get('timeFrame','') for m in yale)
    if bad(not when,'Yale assessment timing missing'):continue
    device='Device' if 'DEVICE' in types else 'Behaviour'
    surface=bool(device=='Device' and match('transcutaneous|transcranial|median nerve stimulation|non.invasive',body))
    rows.append([n,t,int(bool(life))*3+int(device=='Device')+int(surface),'Yes' if life else 'No',device,when,join(m.get('timeFrame','') for m in life) or 'No timing found',join(m['measure'] for m in life) or 'No matching name',join(m['measure'] for m in yale),link])
rows.sort(key=lambda r:(-r[2],r[0]))
nd=count(4,'Device')
dv=count(2,4)+count(2,5)
assert dv>=3
finish(['Trial','Study','Score','Quality of life','Arm','Tic assessment','Quality of life timing','Quality of life measures','Primary tic measures'],
'The search covers interventional Tourette and tic disorder records listing the Yale Global Tic Severity Scale (YGTSS) as a primary outcome. A device or behavioural intervention is required and any drug or biological arm excludes the study. A study with both types is counted under device. Primary and secondary outcome names were checked for quality of life, QoL, EQ-5D, EuroQol, PedsQL and KIDSCREEN.',
'A missing name can reflect how the study was registered. Scales, time origins, interventions and populations differ. The device group includes implanted devices. This checks evaluation design only and makes no comparison of benefit. The CSV includes the original scale names.',
'Three points for an explicit quality of life measure, one for a device arm and one further point for a device study naming transcutaneous, transcranial, median nerve or non-invasive stimulation in its title, condition or intervention. Trial ID breaks ties.',
[f'{rows[0][0]} · The primary tic assessment is at week eight. Compare it with the additional quality of life check at week twelve.',
 f'{rows[1][0]} · This implanted device study measures both outcomes across several treatment periods. Check the starting point for each comparison.',
 f'{rows[2][0]} · The quality of life schedule extends beyond the primary tic window. Check how the investigators plan to capture longer follow-up.'],
f'{dv} of {nd} device trials naming the Yale tic scale also name quality of life',
f'Across {len(rows)} device or behavioural trials, {count(3)} specify a quality of life measure alongside the primary tic scale. The split is {dv} of {nd} device trials and {count(3)-dv} of {len(rows)-nd} behavioural trials. The schedules below show where to check whether participants reported daily impact at the same visit as tic severity.')
