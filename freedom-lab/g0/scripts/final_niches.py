import json,re
S=json.load(open('data/search/results.json'))
M={r['id']:r for r in json.load(open('data/master.json'))}
top={}
for o in (0,1000,2000):
    for i in json.load(open(f'data/store_{o}.json'))['data']['items']: top[i['id']]=i
pool=dict(top)
for v in S.values():
    for i in v: pool.setdefault(i['id'],i)
# (include regex, exclude regex) on title+name
N={
'N01_ats_career_jobs':(r'greenhouse|\blever\b|ashby|workday|smartrecruiters|workable|recruitee|\bats\b|career[- ]?(site|page)|careers[- ]page|teamtailor|bamboohr|personio|icims|jobvite',r'indeed|linkedin|glassdoor|odds|nba|nfl'),
'N02_app_store_data':(r'app[- ]?store|google[- ]?play|play[- ]?store|\baso\b|itunes|ios app',r'shopify|chrome|wordpress|atlassian|slack|hubspot|salesforce'),
'N03_screenshot_render':(r'screenshot|url[- ]to[- ]pdf|html[- ]to[- ]pdf|web ?page to pdf|og[- ]image',r'instagram|tiktok|youtube|facebook'),
'N04_pdf_ocr_docs':(r'\bpdf\b|\bocr\b|docx|document (pars|extract|convert)|image[- ]to[- ]text',r'instagram|tiktok|carfax|screenshot|facebook|youtube|google[- ]lens|deed|franchise'),
'N05_media_transcription':(r'audio|speech[- ]to[- ]text|whisper|video[- ]to[- ]text|media[- ]transcri|podcast transcri',r'instagram|tiktok|youtube|facebook|reel|twitter|\bx\b|spotify|linkedin|downloader|frame'),
'N06_tech_seo_audit':(r'seo[- ]audit|site[- ]audit|broken[- ]link|sitemap|lighthouse|pagespeed|web[- ]vitals|accessib|wcag|url[- ]status|status[- ]checker|redirect|meta[- ]tag|on-page|technical seo|link[- ]check|robots\.?txt|llms\.?txt|schema[- ](markup|valid)|structured[- ]data',r'facebook|instagram|ahrefs|semrush|backlink'),
'N07_company_registry_kyb':(r'companies[- ]house|company[- ]regist|business[- ]regist|secretary[- ]of[- ]state|business[- ]entity|\blei\b|gleif|opencorporates|\bkyb\b|handelsregister|sirene|\bkvk\b|\babn\b|cnpj|northdata|company[- ]data|commercial[- ]regist|trade[- ]regist',r'linkedin|google[- ]maps|imprint|crunchbase|leads'),
'N08_dataset_utilities':(r'dedup|merge|dataset[- ](transform|filter|clean|export|merge|tool)|google[- ]sheets|csv|airtable|json[- ]to|to[- ]excel|data[- ]clean',r'scraper(?!.*dataset)|linkedin|instagram|google[- ]maps'),
'N09_gov_tenders_contracts':(r'tender|procure|sam[.-]?gov|grants[.-]gov|usaspending|\brfps?\b|government[- ](bid|contract)|\bted\b|federal[- ]contract|licitac|gebiz|bids',r'ebay|auction|odds|govdeals'),
'N10_domain_dns_intel':(r'whois|rdap|\bdns\b|domain[- ](age|avail|check|lookup|info|expir|intel|search|name)|expired[- ]domain|ssl|subdomain|certificate|spf|dkim|dmarc|\bmx\b|blacklist|deliverab',r'rating|authority|semrush|ahrefs|ads|linkedin|email[- ]find|decision'),
'X11_sec_edgar':(r'\bsec\b|edgar|13f|10-k|form[- ]4|form[- ]d\b|insider[- ]trad',r'tiktok|instagram|youtube|seconds'),
'X12_trademark_patent':(r'patent|trademark|uspto|euipo|wipo',r'$^'),
'X13_rss_feeds':(r'\brss\b|atom[- ]feed|feed[- ]reader',r'$^'),
'X14_shopify_products':(r'shopify|woocommerce',r'app[- ]?store|leads|store[- ]list|review'),
'X15_tech_stack':(r'tech[- ]?stack|technolog(y|ies)[- ](detect|lookup|profil|scrap|check|stack|finder)|wappalyzer|builtwith',r'$^'),
'X16_scholar_open':(r'arxiv|openalex|crossref|scholar|research[- ]paper|pubmed|academic',r'$^'),
'X17_gov_health_open':(r'\bfda\b|openfda|clinical[- ]?trial|\bnpi\b|medicare|recall',r'$^'),
'X18_dev_ecosystem':(r'github|\bnpm\b|pypi|hacker[- ]?news|stack[- ]?overflow|hugging',r'email'),
'X19_wayback_archive':(r'wayback|archive\.org|internet[- ]archive|common[- ]?crawl',r'$^'),
'X20_weather_geo_open':(r'weather|openstreetmap|\bosm\b|overpass|air[- ]quality|geocod',r'google'),
}
out={}
for n,(inc,exc) in N.items():
    a,b=re.compile(inc,re.I),re.compile(exc,re.I)
    m=[]
    for i in pool.values():
        t=i['title']+' '+i['name']
        if a.search(t) and not b.search(t): m.append(i)
    m.sort(key=lambda i:-i['stats'].get('totalUsers30Days',0))
    out[n]=[i['id'] for i in m]
    u=[i['stats'].get('totalUsers30Days',0) for i in m]
    print(f"{n}: n={len(m)} sumU30={sum(u)} n>=20={sum(1 for x in u if x>=20)} n>=100={sum(1 for x in u if x>=100)} top={u[0] if u else 0} top3={sum(u[:3])}")
    for i in m[:6]: print('     ',i['stats'].get('totalUsers30Days',0),i['username']+'/'+i['name'],'|',i['title'][:60])
json.dump(out,open('data/niche_ids.json','w')); json.dump(pool,open('data/pool.json','w'))
