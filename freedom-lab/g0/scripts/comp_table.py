import json,os,csv,statistics as S,sys
sys.path.insert(0,'scripts')
N=json.load(open('data/niche_ids.json')); P=json.load(open('data/pool.json'))
def price(pi):
    if not pi: return ('',None,None,'',None)
    m=pi.get('pricingModel')
    if m=='PAY_PER_EVENT':
        ev=(pi.get('pricingPerEvent') or {}).get('actorChargeEvents') or {}
        prim=[(k,e) for k,e in ev.items() if e.get('isPrimaryEvent')] or [(k,e) for k,e in ev.items() if k!='apify-actor-start'] or list(ev.items())
        if not prim: return (m,None,None,'',None)
        k,e=prim[0]; t=e.get('eventTieredPricingUsd') or {}
        g=lambda x:(t.get(x) or {}).get('tieredEventPriceUsd',e.get('eventPriceUsd'))
        st=ev.get('apify-actor-start'); sp=None
        if st and k!='apify-actor-start':
            tt=st.get('eventTieredPricingUsd') or {}; sp=(tt.get('BRONZE') or {}).get('tieredEventPriceUsd',st.get('eventPriceUsd'))
        return (m,g('FREE'),g('BRONZE'),k,sp)
    return (m,pi.get('pricePerUnitUsd',0),pi.get('pricePerUnitUsd',0),m,None)
rows=[]
for n,l in N.items():
    for i in l:
        it=P[i]; st=it['stats']; u=st.get('totalUsers30Days',0)
        if u<5: continue
        d=json.load(open(f'data/detail/{i}.json')) if os.path.exists(f'data/detail/{i}.json') else {}
        ds=d.get('stats') or {}; r=ds.get('publicActorRunStats30Days') or {}; tot=r.get('TOTAL') or 0
        iss=json.load(open(f'data/issues/{i}.json')) if os.path.exists(f'data/issues/{i}.json') else {}
        m,f,b,ev,sp=price(it.get('currentPricingInfo'))
        rows.append(dict(niche=n,slug=f"{it['username']}/{it['name']}",title=it['title'],categories='|'.join(it.get('categories',[])),
          users_30d=u,users_7d=st.get('totalUsers7Days'),users_90d=st.get('totalUsers90Days'),users_total=st.get('totalUsers'),
          runs_30d=tot,succeeded_30d=r.get('SUCCEEDED',''),failed_30d=r.get('FAILED',''),timedout_30d=r.get('TIMED-OUT',''),aborted_30d=r.get('ABORTED',''),
          success_rate_30d=round(r.get('SUCCEEDED',0)/tot,4) if tot else '',runs_total=st.get('totalRuns'),
          pricing_model=m,primary_event=ev,price_free_usd=f,price_bronze_usd=b,price_per_1k_bronze_usd=round(b*1000,3) if b else b,start_fee_bronze_usd=sp if sp is not None else '',
          rating=round(st['actorReviewRating'],2) if st.get('actorReviewRating') else '',review_count=st.get('actorReviewCount',0),bookmarks=ds.get('bookmarkCount',''),
          open_issues=iss.get('open',''),closed_issues=iss.get('closed',''),issue_response_days=round(iss['resp_days'],2) if iss.get('resp_days') is not None else '',
          created_at=(d.get('createdAt') or '')[:10],modified_at=(d.get('modifiedAt') or '')[:10],last_run_at=(d.get('lastRunStartedAt') or '')[:10],
          is_deprecated=d.get('isDeprecated',''),notice=it.get('notice',''),url=it.get('url') or f"https://apify.com/{it['username']}/{it['name']}",retrieved='2026-12-08'))
json.dump(rows,open('data/competitors.json','w'))
w=csv.DictWriter(open('data/COMPETITORS.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(len(rows))
import collections
for n in N:
    m=[r for r in rows if r['niche']==n]
    if not m: continue
    u=[r['users_30d'] for r in m]; sr=[r['success_rate_30d'] for r in m if r['success_rate_30d']!='' and r['runs_30d']>=30]
    pr=[r['price_per_1k_bronze_usd'] for r in m if r['price_per_1k_bronze_usd']]
    rv=[r for r in m if r['review_count']>=3]; oi=[r['open_issues'] for r in m if r['open_issues']!='']
    new=[r for r in m if r['created_at']>='2026-06-08']
    grow=sum(r['users_30d'] for r in new)
    print(f"{n}: n={len(m)} sumU30={sum(u)} top={u[0]} top3share={sum(u[:3])/sum(u):.2f} n>=50={sum(1 for x in u if x>=50)} runs30={sum(r['runs_30d'] for r in m)} medSR={S.median(sr) if sr else None:.3f} SR<.9={sum(1 for x in sr if x<.9)}/{len(sr)} medP1k={S.median(pr) if pr else None} p25-75={sorted(pr)[len(pr)//4] if pr else None}-{sorted(pr)[3*len(pr)//4] if pr else None} rated>=3={len(rv)} medRating={S.median([r['rating'] for r in rv]) if rv else None} openIss={sum(oi) if oi else None} new<6mo={len(new)} newU30={grow}")
