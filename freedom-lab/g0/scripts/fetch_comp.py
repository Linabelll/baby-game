import json,os,re,time,urllib.request,concurrent.futures as cf
N=json.load(open('data/niche_ids.json')); P=json.load(open('data/pool.json'))
ids=[]
for n,l in N.items():
    for i in l:
        u=P[i]['stats'].get('totalUsers30Days',0)
        if u>=5 and i not in ids: ids.append(i)
print('competitors >=5 u30:',len(ids),flush=True)
def detail(i):
    p=f"data/detail/{i}.json"
    if os.path.exists(p): return
    for a in range(4):
        try:
            d=json.load(urllib.request.urlopen(f"https://api.apify.com/v2/acts/{i}",timeout=40))['data']
            for k in ('deploymentKey','versions','exampleRunInput','pictureUrl'): d.pop(k,None)
            json.dump(d,open(p,'w')); return
        except Exception as e: time.sleep(2*(a+1))
def issues(i):
    p=f"data/issues/{i}.json"
    if os.path.exists(p): return
    it=P[i]; url=f"https://apify.com/{it['username']}/{it['name']}/issues"
    for a in range(3):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (market research; low volume)'})
            h=urllib.request.urlopen(req,timeout=60).read().decode('utf-8','ignore')
            o=re.search(r'openIssuesCount\\?":(\d+)',h); c=re.search(r'closedIssuesCount\\?":(\d+)',h); r=re.search(r'issueResponseTimeDays\\?":([\d.]+|null)',h)
            titles=re.findall(r'\\?"title\\?":\\?"([^"\\]{5,140})\\?",\\?"(?:status|state|createdAt)',h)[:15]
            json.dump({'open':int(o.group(1)) if o else None,'closed':int(c.group(1)) if c else None,'resp_days':(None if not r or r.group(1)=='null' else float(r.group(1))),'titles':titles},open(p,'w')); return
        except Exception as e: err=str(e); time.sleep(3*(a+1))
    print('ISSFAIL',url,err,flush=True)
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(detail,ids))
main=[i for n,l in N.items() if n.startswith('N') for i in l if P[i]['stats'].get('totalUsers30Days',0)>=10]
main=list(dict.fromkeys(main)); print('issues pages:',len(main),flush=True)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(issues,main))
print('done',len(os.listdir('data/issues')))
