import json,sys,os,time,urllib.request,concurrent.futures as cf
D=sys.argv[1]
items=[]
for o in (0,1000,2000): items+=json.load(open(f'{D}/store_{o}.json'))['data']['items']
def get(i):
    p=f"{D}/detail/{i['id']}.json"
    if os.path.exists(p) and os.path.getsize(p)>50: return 1
    for a in range(4):
        try:
            with urllib.request.urlopen(f"https://api.apify.com/v2/acts/{i['id']}",timeout=40) as r:
                d=json.load(r)['data']
            for k in ('deploymentKey','versions','exampleRunInput','pictureUrl'): d.pop(k,None)
            json.dump(d,open(p,'w')); return 1
        except Exception as e:
            err=str(e); time.sleep(2*(a+1))
    print('FAIL',i['id'],err,flush=True); return 0
with cf.ThreadPoolExecutor(6) as ex: print(sum(ex.map(get,items)))
