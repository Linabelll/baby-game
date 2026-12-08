import json,urllib.request,urllib.parse,time,sys,os
Q={
'ats_jobs':['greenhouse jobs','lever jobs','ashby jobs','career site jobs','ats jobs','workday jobs','smartrecruiters','workable jobs','recruitee','company careers jobs api'],
'company_registry':['companies house','company registry','secretary of state business','business entity search','gleif lei','opencorporates','kyb company','handelsregister','sirene','company lookup official'],
'app_store':['app store reviews','google play reviews','app store scraper','google play scraper','aso keyword','itunes search'],
'dataset_utils':['dataset dedupe','merge datasets','dataset transform','google sheets export','csv to json','dataset filter','airtable export','data cleaning'],
'screenshot':['website screenshot','screenshot api','full page screenshot','url to pdf','html to pdf','og image'],
'seo_audit':['seo audit','broken link checker','sitemap extractor','lighthouse','pagespeed','core web vitals','accessibility audit','url status checker','redirect checker','meta tags checker'],
'pdf_doc':['pdf to markdown','pdf text extractor','pdf ocr','document parser','pdf to json','docx to markdown'],
'transcription':['audio transcription','whisper transcription','video to text','speech to text','podcast transcript'],
'ip_trademark_patent':['uspto trademark','trademark search','patent search','google patents','euipo','patentsview'],
'gov_tenders':['sam.gov','government contracts','tenders','ted europa tenders','grants.gov','usaspending','rfp bids','public procurement'],
'sec_edgar':['sec edgar','sec filings','13f','insider trading form 4','10-k','form d'],
'shopify_products':['shopify products','shopify scraper','products.json','woocommerce products'],
'rss_feeds':['rss feed','rss reader','atom feed','news rss','feed monitor'],
'dns_whois':['whois','rdap','dns lookup','domain availability','ssl certificate','subdomain finder','domain age'],
'tech_stack':['tech stack detector','website technology','wappalyzer','builtwith'],
'website_change':['website change monitor','page change detection','content monitor','price drop monitor','uptime monitor'],
'open_gov_health':['openfda','fda recalls','clinical trials','pubmed','npi registry','cms medicare'],
'scholar_open':['arxiv','openalex','crossref','semantic scholar','research papers'],
'wayback':['wayback machine','internet archive','common crawl'],
'github_dev':['github repositories','github api','npm packages','pypi','hacker news','stack overflow','product hunt','hugging face models'],
'bluesky':['bluesky','mastodon'],
'weather_geo':['weather api','openstreetmap','overpass poi','geocoding','air quality'],
'crypto_market':['coingecko','crypto prices','defillama','dexscreener','binance klines'],
'fin_macro':['fred economic','exchange rates','ecb rates','world bank data','treasury yields','economic calendar'],
'wikipedia':['wikipedia','wikidata'],
'llms_txt_ai_seo':['llms.txt','ai readiness','robots.txt','schema markup','structured data validator','json-ld'],
'email_dns_deliverability':['spf dkim dmarc','email deliverability','mx lookup','blacklist check'],
'youtube_official':['youtube data api','youtube channel statistics'],
'steam_games':['steam','steam reviews','epic games'],
'nonprofit_990':['nonprofit 990','irs nonprofit','charity','propublica'],
}
out={}
for n,qs in Q.items():
    seen={}
    for q in qs:
        u='https://api.apify.com/v2/store?'+urllib.parse.urlencode({'search':q,'limit':60,'sortBy':'relevance'})
        for a in range(3):
            try:
                d=json.load(urllib.request.urlopen(u,timeout=40))['data']; break
            except Exception as e: time.sleep(2); d={'items':[],'total':-1}
        for i in d['items']:
            i.pop('readmeSummary',None);i.pop('pictureUrl',None);i.pop('userPictureUrl',None)
            i['_q']=q; seen.setdefault(i['id'],i)
        print(n,q,d.get('total'),len(d['items']),flush=True)
        time.sleep(0.15)
    out[n]=list(seen.values())
json.dump(out,open('data/search/results.json','w'))
print({k:len(v) for k,v in out.items()})
