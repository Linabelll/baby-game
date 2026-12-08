import json,re,sys
S=json.load(open('data/search/results.json'))
F={
'ats_jobs':r'greenhouse|lever\b|ashby|workday|smartrecruiters|workable|recruitee|\bats\b|career (site|page)|careers? page|company careers',
'company_registry':r'companies house|company regist|business regist|secretary of state|business entity|\blei\b|gleif|opencorporates|kyb|handelsregister|sirene|\bkvk\b|\babn\b|cnpj|registry',
'app_store':r'app store|google play|play store|\baso\b|itunes',
'dataset_utils':r'dataset|dedup|merge|google sheets|csv|airtable|data clean|json to|excel',
'screenshot':r'screenshot|to pdf|og image|web ?page capture',
'seo_audit':r'seo audit|site audit|broken link|sitemap|lighthouse|pagespeed|web vitals|accessib|wcag|status check|redirect|meta tag|on-page|technical seo|link check',
'pdf_doc':r'\bpdf\b|\bocr\b|docx|document',
'transcription':r'transcri|speech|whisper|audio to text|video to text',
'ip_trademark_patent':r'patent|trademark|uspto|euipo|wipo',
'gov_tenders':r'tender|procure|sam\.gov|\bsam\b|grants|usaspending|\brfp\b|\bbids?\b|government contract|\bted\b|federal contract',
'sec_edgar':r'\bsec\b|edgar|13f|10-k|form 4|form d\b|insider',
'shopify_products':r'shopify|woocommerce|products\.json',
'rss_feeds':r'\brss\b|atom|\bfeeds?\b',
'dns_whois':r'whois|rdap|\bdns\b|domain|ssl|subdomain|certificate',
'tech_stack':r'tech ?stack|technolog|wappalyzer|builtwith',
'website_change':r'change|monitor|uptime|diff|watch',
'open_gov_health':r'fda|clinical|pubmed|\bnpi\b|medicare|cms\b|recall|drug',
'scholar_open':r'arxiv|openalex|crossref|scholar|research paper|academic|pubmed',
'wayback':r'wayback|archive|common ?crawl',
'github_dev':r'github|\bnpm\b|pypi|hacker ?news|stack ?overflow|product ?hunt|hugging',
'bluesky':r'bluesky|mastodon',
'weather_geo':r'weather|openstreetmap|\bosm\b|overpass|geocod|air quality',
'crypto_market':r'coingecko|crypto|defillama|dexscreener|binance|coinmarketcap',
'fin_macro':r'fred|exchange rate|\becb\b|world bank|treasury|economic|forex|currency',
'wikipedia':r'wikipedia|wikidata',
'llms_txt_ai_seo':r'llms\.?txt|ai readiness|robots\.?txt|schema|structured data|json-?ld|\bgeo\b|ai seo|ai visibility',
'email_dns_deliverability':r'spf|dkim|dmarc|deliverab|\bmx\b|blacklist|blocklist',
'youtube_official':r'youtube',
'steam_games':r'steam|epic games',
'nonprofit_990':r'nonprofit|990|charit|irs\b|propublica',
}
def pr(pi):
    if not pi: return None
    if pi.get('pricingModel')!='PAY_PER_EVENT': return 0 if pi.get('pricingModel')=='FREE' else pi.get('pricePerUnitUsd')
    ev=(pi.get('pricingPerEvent') or {}).get('actorChargeEvents') or {}
    c=[e for k,e in ev.items() if e.get('isPrimaryEvent')] or [e for k,e in ev.items() if k!='apify-actor-start'] or list(ev.values())
    if not c: return None
    e=c[0]; t=e.get('eventTieredPricingUsd') or {}
    return (t.get('BRONZE') or {}).get('tieredEventPriceUsd',e.get('eventPriceUsd'))
res={}
for n,items in S.items():
    rx=re.compile(F[n],re.I)
    m=[i for i in items if rx.search(i['title']+' '+i['name']+' '+(i.get('description') or '')[:200])]
    m.sort(key=lambda i:-i['stats'].get('totalUsers30Days',0))
    res[n]=m
    tu=sum(i['stats'].get('totalUsers30Days',0) for i in m)
    ge20=sum(1 for i in m if i['stats'].get('totalUsers30Days',0)>=20)
    rated=[i for i in m if i['stats'].get('actorReviewCount',0)>=3]
    print(f"\n== {n}: relevant={len(m)} sumU30={tu} n>=20u={ge20} top={m[0]['stats'].get('totalUsers30Days') if m else 0} top3share={sum(i['stats'].get('totalUsers30Days',0) for i in m[:3])/max(tu,1):.2f}")
    if len(sys.argv)>1 and (sys.argv[1]=='-' or n in sys.argv[1:]):
        for i in m[:int(sys.argv[-1]) if sys.argv[-1].isdigit() else 12]:
            s=i['stats']
            print(f"   {s.get('totalUsers30Days',0):>5} u30 | tot {s.get('totalUsers',0):>6} | ${pr(i.get('currentPricingInfo'))} | {round(s.get('actorReviewRating') or 0,2)}★({s.get('actorReviewCount',0)}) | {i['username']}/{i['name']} — {i['title'][:60]}")
json.dump({k:[i['id'] for i in v] for k,v in res.items()},open('data/search/relevant_ids.json','w'))
