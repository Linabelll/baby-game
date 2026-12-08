import json,sys,os,csv
D=sys.argv[1]
items=[]
for o in (0,1000,2000): items+=json.load(open(f'{D}/store_{o}.json'))['data']['items']
def price(pi):
    if not pi: return ('',None,None,'')
    m=pi.get('pricingModel')
    if m=='PAY_PER_EVENT':
        ev=(pi.get('pricingPerEvent') or {}).get('actorChargeEvents') or {}
        prim=None
        for k,e in ev.items():
            if e.get('isPrimaryEvent'): prim=(k,e)
        if not prim and ev:
            c=[(k,e) for k,e in ev.items() if k!='apify-actor-start'] or list(ev.items())
            prim=c[0]
        if not prim: return (m,None,None,'')
        k,e=prim
        t=e.get('eventTieredPricingUsd') or {}
        f=(t.get('FREE') or {}).get('tieredEventPriceUsd', e.get('eventPriceUsd'))
        b=(t.get('BRONZE') or {}).get('tieredEventPriceUsd', e.get('eventPriceUsd'))
        st=ev.get('apify-actor-start')
        return (m,f,b,k+('|+start' if st and k!='apify-actor-start' else ''))
    if m=='PRICE_PER_DATASET_ITEM': return (m,pi.get('pricePerUnitUsd'),pi.get('pricePerUnitUsd'),'item')
    if m=='FLAT_PRICE_PER_MONTH': return (m,pi.get('pricePerUnitUsd'),pi.get('pricePerUnitUsd'),'month')
    return (m,0,0,'')
rows=[]
for rank,i in enumerate(items,1):
    p=f"{D}/detail/{i['id']}.json"
    d=json.load(open(p)) if os.path.exists(p) else {}
    s=d.get('stats') or {}
    r=s.get('publicActorRunStats30Days') or {}
    tot=r.get('TOTAL') or 0
    m,f,b,ev=price(i.get('currentPricingInfo'))
    st=i['stats']
    rows.append(dict(rank=rank,id=i['id'],slug=f"{i['username']}/{i['name']}",title=i['title'],
      categories='|'.join(i['categories']),users_30d=st.get('totalUsers30Days'),users_7d=st.get('totalUsers7Days'),users_90d=st.get('totalUsers90Days'),users_total=st.get('totalUsers'),
      runs_total=st.get('totalRuns'),runs_30d=tot,succeeded_30d=r.get('SUCCEEDED',''),failed_30d=r.get('FAILED',''),timedout_30d=r.get('TIMED-OUT',''),aborted_30d=r.get('ABORTED',''),
      success_rate_30d=round(r.get('SUCCEEDED',0)/tot,4) if tot else '',
      pricing_model=m,primary_event=ev,price_free_usd=f,price_bronze_usd=b,
      rating=round(st['actorReviewRating'],2) if st.get('actorReviewRating') else '',review_count=st.get('actorReviewCount',0),
      bookmarks=s.get('bookmarkCount',''),created_at=(d.get('createdAt') or '')[:10],modified_at=(d.get('modifiedAt') or '')[:10],last_run_at=(d.get('lastRunStartedAt') or '')[:10],
      is_deprecated=d.get('isDeprecated',''),notice=i.get('notice'),badge=i.get('badge') or '',source_hidden=d.get('isSourceCodeHidden',''),
      description=(i.get('description') or '').replace('\n',' ')[:300],url=i['url']))
json.dump(rows,open(f'{D}/master.json','w'))
w=csv.DictWriter(open(f'{D}/master.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(len(rows),sum(1 for r in rows if r['runs_30d']))
