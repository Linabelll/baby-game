import json,re,sys,statistics as S
R=json.load(open('data/master.json'))
N={
 'sec_edgar':r'\bsec\b|edgar|10-k|13f|insider trad',
 'patents_trademarks':r'patent|trademark|uspto|euipo|wipo',
 'gov_tenders_grants':r'tender|procurement|sam\.gov|grants?\.gov|\bted\b|rfp|government contract|usaspending',
 'company_registry':r'companies house|opencorporates|company regist|business regist|secretary of state|handelsregister|\bsiren|\bkvk\b|\babn\b|registry',
 'clinical_pubmed_science':r'pubmed|clinical ?trial|arxiv|scholar|semantic scholar|openalex|crossref|research paper|biorxiv',
 'fda_recalls_safety':r'\bfda\b|recall|cpsc|openfda|safety gate',
 'whois_dns_domain':r'whois|rdap|\bdns\b|domain (age|avail|info|check|lookup)|expired domain|ssl cert|subdomain',
 'tech_stack':r'tech ?stack|technology (detect|lookup|profil)|wappalyzer|builtwith',
 'seo_audit_site':r'seo audit|site audit|broken link|sitemap|lighthouse|pagespeed|core web vitals|meta tag|on-page',
 'ats_jobs':r'greenhouse|lever\b|ashby|workday|smartrecruiters|\bats\b|career page|remotive|remoteok|we work remotely',
 'app_stores':r'app store|google play|play store|ios app|android app',
 'github_dev':r'github|npm\b|pypi|docker hub|stack ?overflow|hacker ?news|product ?hunt|hugging ?face',
 'rag_web_content':r'\brag\b|markdown|llm|website content|content crawler|web ?page to|html to',
 'crypto_defi':r'crypto|coinmarketcap|coingecko|defi|token|blockchain|dex\b|polymarket|binance',
 'stocks_finance':r'stock|yahoo finance|earnings|tradingview|forex|financial statement|dividend|\betf\b',
 'osm_places':r'openstreetmap|overpass|\bosm\b|foursquare|yelp fusion',
 'weather_env':r'weather|air quality|earthquake|noaa|climate',
 'shopify_ecom_open':r'shopify|woocommerce',
 'wayback_archive':r'wayback|archive\.org|common ?crawl',
 'bluesky_fediverse':r'bluesky|mastodon|fediverse|lemmy',
 'podcast_rss':r'podcast|\brss\b|feed reader|news feed',
 'wikipedia':r'wikipedia|wikidata',
 'email_validation':r'email (verif|valid)|verify email|mx record',
 'pdf_doc_tools':r'\bpdf\b|\bocr\b|docx|document (pars|convert|extract)',
 'youtube_transcript':r'transcript|subtitle|caption',
 'google_trends_kw':r'google trends|keyword (research|planner|suggest)|autocomplete|people also ask',
 'gov_open_data_misc':r'court|legisl|congress|federal register|regulat|sanction|ofac|census|open data|data\.gov|eurostat|world bank',
 'real_estate_open':r'property record|land regist|building permit|permit|zoning|foreclos|hmda|parcel',
 'vehicle_open':r'\bvin\b|nhtsa|vehicle recall|license plate',
 'flights_transport':r'flight|airline|transit|opensky|train',
 'steam_gaming':r'steam|twitch|epic games|playstation|xbox|roblox',
 'reviews_trust':r'trustpilot|g2\b|capterra|glassdoor',
 'ai_brand_visibility':r'ai (search|visibility|overview|mode)|chatgpt|perplexity|geo\b|llm mention|answer engine',
 'mcp_servers':r'\bmcp\b',
 'ad_libraries':r'ad library|ads library|ads transparency|ad transparency',
 'esg_nonprofit':r'nonprofit|990|charity|foundation grant|\besg\b',
 'import_export':r'customs|import|export data|bill of lading|hs code|comtrade|tariff',
 'domain_leads_contact':r'contact (detail|info|scrap)|email (extract|scrap|find)',
 'npi_healthcare':r'\bnpi\b|doctor|physician|healthcare provider|cms\b|medicare|hospital',
 'license_professional':r'license (lookup|verif)|contractor licen|bar association|attorney|lawyer',
 'university_edu':r'universit|college|course|udemy|coursera|scholarship',
 'events':r'eventbrite|meetup|luma|conference|ticketmaster',
}
out={}
for n,p in N.items():
    rx=re.compile(p,re.I)
    m=[r for r in R if rx.search(r['title']+' '+r['slug']+' '+r['description'])]
    if not m: continue
    m.sort(key=lambda r:-r['users_30d'])
    tu=sum(r['users_30d'] for r in m)
    sr=[r['success_rate_30d'] for r in m if r['success_rate_30d']!='' and r['runs_30d']>=30]
    pr=[r['price_bronze_usd'] for r in m if r['price_bronze_usd']]
    out[n]=m
    print(f"\n== {n}: n={len(m)} users30={tu} top1share={m[0]['users_30d']/max(tu,1):.2f} top3share={sum(r['users_30d'] for r in m[:3])/max(tu,1):.2f} medSR={S.median(sr) if sr else None} lowSR<0.9={sum(1 for x in sr if x<.9)}/{len(sr)} medPrice={S.median(pr) if pr else None}")
    if len(sys.argv)>1 and n not in sys.argv[1:]: continue
    k=8 if len(sys.argv)==1 else 40
    for r in m[:k]:
        print(f"   {r['users_30d']:>6} u30 | runs30 {r['runs_30d']:>8} | SR {r['success_rate_30d']} | ${r['price_bronze_usd']} {r['primary_event'][:22]} | {r['rating']}★({r['review_count']}) | mod {r['modified_at']} | {r['slug']} — {r['title'][:50]}")
