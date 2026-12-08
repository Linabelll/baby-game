# Freedom Lab v2｜G0 市場調研

查核日期：2026-12-08（所有 Apify 數據皆為當日擷取的快照）
結論摘要：見 [DECISION.md](DECISION.md)。本文件是證據。

---

## 1. 方法與樣本

| 項目 | 內容 |
|---|---|
| 主要資料源 | Apify 官方公開 API：`GET https://api.apify.com/v2/store`（清單）、`GET https://api.apify.com/v2/acts/{id}`（單一 Actor 詳情），皆免登入 |
| 輔助資料源 | Apify Store 公開頁面 `apify.com/{user}/{actor}/issues`（頁面內嵌的 Issue 計數；`robots.txt` 允許） |
| 規則文件 | `docs.apify.com` 官方文件與法律條款（直接讀取全文） |
| Store 總量 | 132,750 個 Actor（API 回傳的 `total`） |
| 樣本 A | 依熱門度排序的前 3,000 個 Actor，全部取得清單＋詳情 → `data/STORE_SAMPLE_TOP3000.csv` |
| 樣本 B | 對 30 個合規候選利基做全站關鍵字搜尋（共 190+ 個查詢），以標題比對歸類，保留近 30 天用戶 ≥5 者 → `COMPETITORS.csv`（500 列、488 個不重複 Actor） |
| 合計 | **3,380 個不重複 Actor**（需求為 ≥500，已達成） |
| 重現方式 | `scripts/` 內為實際使用的擷取與分析腳本 |

### 各欄位的取得狀況

| 你要求的欄位 | 來源 | 狀況 |
|---|---|---|
| 名稱、分類 | Store API | 完整 |
| 近 30 天活躍用戶、累計用戶 | Store API `stats.totalUsers30Days` / `totalUsers` | 完整 |
| 執行成功率 | 詳情 API `publicActorRunStats30Days`（SUCCEEDED ÷ TOTAL） | 完整 |
| 價格 | Store API `currentPricingInfo`（各折扣階梯的事件單價） | 完整；本報告以 BRONZE 階梯的主要事件價格為準 |
| 評分、評論數 | Store API `actorReviewRating` / `actorReviewCount` | 完整。**評論內文 API 不提供，未取得** |
| 問題回報 | Issues 頁面內嵌的未結/已結數量、回覆時間中位數 | 僅對 10 個入選利基中 MAU ≥10 的 224 個 Actor 擷取 |
| 維護狀態 | 詳情 API `modifiedAt`、`lastRunStartedAt`、`isDeprecated`、`notice` | 完整。注意：`modifiedAt` 會被自動建置更新，不能單獨代表有人維護 |

### 三個必須先講清楚的限制

1. **用戶數不是付費客戶數。** `totalUsers30Days` 包含免費方案用戶。Apify 文件明載：免費方案用戶不計入創作者收益（「Users on the free plan are excluded from the calculation. They don't bring you revenue」）。Apify 不公開任何 Actor 的付費用戶數或營收，本報告**沒有**任何單一 Actor 的實際營收數字。
2. **營收只能建模，不能量測。** 公開資料有執行次數，沒有「每次執行產出幾筆結果」，所以無法由 執行數 × 單價 推出營收。所有金額估計都標示為模型並列出假設。
3. **利基歸類是關鍵字比對。** 有雜訊（例如 N07 混入了幾個求職網站爬蟲）。各利基的加總數字應視為量級，不是精確值。

---

## 2. Store 整體輪廓（樣本 A，前 3,000 名）

| 指標 | 數值 |
|---|---|
| 近 30 天用戶中位數 | 39 |
| 第 1,000 名的近 30 天用戶 | 71 |
| 近 30 天用戶 ≥100 的 Actor | 837 個 |
| 近 30 天用戶 ≥1,000 的 Actor | 127 個 |
| 計價模式 | 2,954 個 Pay-per-event、46 個免費 |
| 主要事件單價中位數（BRONZE） | $0.0023（約 $2.3 / 1,000 筆） |
| 執行成功率中位數（30 天執行 ≥100 次者，n=2,721） | 99.3% |
| 成功率 <90% 的比例 | 9.7% |
| 評論 ≥5 則的 Actor | 691 個，評分中位數 4.8；其中 128 個低於 4.0 |
| 每用戶每月執行次數中位數（MAU ≥20 者） | 49.4 |
| 用戶集中度 | 前 3,000 名的「Actor×用戶」合計 1,147,327；Apify 官方帳號自己佔 432,177（38%） |

**解讀：**

- 需求極度集中在頭部。13 萬個 Actor 裡，只有約 840 個每月超過 100 個用戶。
- 「品質不足」的熱門工具確實存在（MAU ≥150 且成功率 <90% 或評分 <4.0 者有 92 個），但**幾乎全部是社群平台、個資名單、需登入來源**：Instagram、Facebook、X、LinkedIn、Apollo/ZoomInfo 類名單、Amazon 評論等。這些都在你的排除清單內。
- 也就是說：Apify 上最大、最痛的市場，正好是你規定不做的市場。符合「官方 API／開放資料」限制的利基，需求普遍小一到兩個數量級。這是本次調研最重要的結構性發現。

---

## 3. 篩選流程

1. **排除條件**（依你的規定）：個資蒐集、登入限制、博弈、成人內容、禁止自動擷取的來源。
   因此排除：所有社群平台、LinkedIn、名單/Email 尋找、Google Maps 商家聯絡資料、Google 搜尋/Trends（無正式公開 API）、電商網站爬蟲、預測市場/運彩賠率、Email 驗證（處理個人 Email）。
2. **候選池**：30 個以官方 API、開放資料或「使用者自供輸入」為基礎的利基（清單見 `scripts/search.py`）。
3. **需求門檻**：利基內合計近 30 天用戶 <700 者先淘汰（10 個列在第 6 節）。
4. **入選 10 個利基**做完整競品擷取與評分。

---

## 4. 十個細分市場

數字為各利基內 MAU ≥5 的 Actor 合計。「新進者」指建立未滿 6 個月者。完整欄位見 `OPPORTUNITY_RANKING.csv`。

| 排名 | 利基 | Actor 數 | 合計 MAU | 合計 30 天執行 | 每用戶執行中位數 | 成功率中位數 | 價格中位數 /1K | 新進者數 | 新進者 MAU 中位數 | 加權分數 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | N01 ATS 企業徵才頁職缺 | 67 | 4,779 | 247,314 | 9.2 | 99.8% | $1.80 | 40 | 18 | **88** |
| 2 | N03 網頁截圖／轉 PDF | 16 | 2,958 | 151,218 | 55.3 | 96.7% | $5.50 | 8 | 8 | 76 |
| 3 | N08 資料集工具（去重、合併、匯出） | 16 | 2,201 | 108,251 | 8.8 | 98.2% | $0.90 | 13 | 44 | 67 |
| 4 | N02 App Store／Google Play 資料 | 45 | 4,066 | 149,535 | 16.8 | 99.3% | $0.45 | 18 | 14 | 64 |
| 5 | N10 網域／DNS／RDAP 情報 | 27 | 878 | 63,595 | 17.4 | 99.8% | $2.70 | 11 | 13 | 63 |
| 6 | N06 技術 SEO 稽核（PageSpeed、Sitemap、壞連結） | 34 | 1,030 | 9,321 | 4.3 | 98.2% | $4.00 | 15 | 24 | 62 |
| 7 | N04 PDF／OCR 文件擷取 | 16 | 933 | 58,346 | 6.9 | 98.6% | $4.50 | 11 | 24 | 56 |
| 8 | N09 政府標案／採購 | 38 | 471 | 12,827 | 10.1 | 99.1% | $3.00 | 24 | 8 | 56 |
| 9 | N07 公司登記／KYB | 57 | 1,396 | 83,165 | 20.9 | 98.9% | $3.42 | 35 | 11 | 55 |
| 10 | N05 影音檔轉錄 | 31 | 1,995 | 23,076 | 7.6 | 99.2% | $6.00 | 24 | 32 | 50 |

### 評分方式

七項、各 0–5 分、加權後滿分 100：需求證據 20、重複使用 15、競品弱點 15、付費可能 15、資料授權 15、低維護 10、低運算 10。
需求、重複使用、價格三項依上表數據給分；其餘為依證據的判斷，理由逐項寫在 `OPPORTUNITY_RANKING.csv`。

### 各利基重點

**N01 ATS 企業徵才頁職缺 — 入選**
- 需求：龍頭 `fantastic-jobs/career-site-job-listing-api` 1,651 MAU、30 天 166,479 次執行（每用戶約 100 次，明確的排程式重複使用）、定價 $12 / 1,000 筆（GOLD 階梯 $4）。第二名 `jobo.world/ats-jobs-api` 360 MAU、30,426 次執行、$3.1 / 1,000。
- 競品弱點：龍頭評分 4.11（14 則）、14 個未結 Issue；Issue 標題包含「Values derived are not correct」「Actor returns identical static results regardless of input」「Filters are no longer working」「Not pulling job」。第二名有「Steep decline in job results returned recently」「Incorrect workplace_type field value」。
- 付費可能：計費單位是「每筆職缺」，一次執行可產出數百到數千筆；這是它與截圖、PDF 類（每次執行 1 個單位）最大的結構差異。
- 風險：近 6 個月有 40 個新進者，其中中位數只拿到 18 MAU；26 個 MAU ≥20 的競品裡已有 9 個標榜增量模式、16 個支援 Workday。

**N03 網頁截圖 — 第二名，淘汰**
- 官方 `apify/screenshot-url` 2,254 MAU、免費、評分 3.88、12 個未結 Issue、回覆時間中位數 89 天，Issue 內容是具體功能缺口（sticky header、cookie 橫幅、emoji 字型、無法設定高度）。品質缺口是十個利基裡最明確的。
- 淘汰原因：76% 用量在免費工具上；付費競品 `cheapapi` 定價 $0.83 / 1,000 張，而瀏覽器渲染的平台成本估計就接近 $0.9 / 1,000 張；每次執行通常只有 1 張。量價相乘後金額太小。

**N08 資料集工具 — 淘汰**
- `lukaskrivka/google-sheets` 904 MAU、成功率 43.3%、回覆時間中位數 79 天，Issue 全是授權失敗。缺口真實。
- 淘汰原因：73% 用量在兩個免費工具（作者為 Apify 員工）；付費替代品定價 $0.2–0.9 / 1,000 列，用戶對這類工具的付費意願低。Google OAuth 應用程式驗證也是額外負擔。

**N02 App 商店資料 — 淘汰**：需求不小，但評論擷取已被壓到 $0.10 / 1,000 筆，競品評分中位數 5.0，沒有品質缺口也沒有價格空間。Google Play 沒有官方資料 API。

**N10 網域情報 — 淘汰**：扣掉 Email 驗證（個資）與第三方 SEO 指標爬蟲後，純 RDAP/DNS 的需求只有數百 MAU，成功率 99.8%，無缺口。

**N06 技術 SEO — 淘汰**：資料授權最乾淨（Google PageSpeed 官方 API、使用者自己的網站），但每用戶每月只執行 4.3 次，龍頭 188 MAU，是一次性使用的工具。

**N04 PDF／OCR、N05 影音轉錄 — 淘汰**：運算最重；轉錄類 96% 的 MAU 來自未滿 6 個月的新品，留存未經證實，且多數輸入其實是社群影片連結。

**N09 政府標案 — 淘汰**：官方 API 齊全，但 Apify 上最大的工具只有 41 MAU。這個需求存在於別的通路，不在 Apify。

**N07 公司登記／KYB — 淘汰**：B2B 付費意願高，但主力產品是美國 50 州州務卿網站的爬蟲，維護成本是十個利基裡最高的。

---

## 5. 入選利基的查核

### 5.1 資料授權（ATS 公開職缺 API）

| 來源 | 讀取已發布職缺是否需驗證 | 文件依據 | 判定 |
|---|---|---|---|
| Greenhouse Job Board API | 否 | developers.greenhouse.io/job-board.html（僅投遞履歷的 POST 需 Basic Auth） | 綠 |
| Lever Postings API | 否 | github.com/lever/postings-api。原文：「all job postings in the `published` state are publicly viewable. These jobs may be scraped by third parties.」 | 綠 |
| Personio XML feed | 否 | support.personio.de 說明文：「you don't need credentials」 | 綠 |
| Ashby Posting API | 否（實測） | developers.ashbyhq.com；文件措辭是給客戶自己的徵才頁使用，未提及第三方 | 偏綠 |
| SmartRecruiters Posting API | 實測免驗證 | 官方兩頁說法互相矛盾；回應含 `creator` 欄位（人名） | 黃，須移除個資欄位 |
| Workable widget 端點 | 免驗證 | 找不到官方文件 | 黃，v1 不做 |
| Recruitee | 目前免驗證 | 文件公告 2027-02-10 起須帶客戶核發的 token | 黃轉紅，v1 不做 |
| Teamtailor | API 需客戶金鑰 | docs.teamtailor.com | 紅，不做 |
| Workday | 找不到官方公開 API | `/wday/cxs/` 為未公開的內部端點 | 紅，不做 |

查核來源說明：Lever 文件為直接讀取全文；其餘廠商的文件敘述來自官方頁面的搜尋摘要（該研究階段的網路白名單未開放這些網域）。Greenhouse、Lever、Ashby、SmartRecruiters 四家我另外做了實測（見下）。

**尚未完成的查核**：各家的 API 使用條款／服務條款全文沒有讀到。目前只能說「官方文件公開了免驗證端點，Lever 明示第三方可擷取」，不能說「各家條款明文允許第三方轉售」。這項列為開工前必做（見 DECISION.md）。

個資：Greenhouse、Lever、Ashby 的實測回應中沒有招募人員姓名或 Email 欄位。SmartRecruiters 有 `creator`。職缺內文偶爾會寫聯絡人，產品規格要求預設移除。

### 5.2 實測（2026-12-08，各 2–3 家公司，單次請求）

| ATS | 公司 | 職缺數 | 回應時間 | 壓縮後大小 | 解壓後大小 |
|---|---|---|---|---|---|
| Greenhouse（含內文） | stripe | 738 | 0.61 秒 | 1,981 KB | 5,657 KB |
| Greenhouse（含內文） | airbnb | 192 | 0.23 秒 | 844 KB | 2,700 KB |
| Greenhouse（含內文） | gitlab | 229 | 0.23 秒 | 1,131 KB | 3,478 KB |
| Greenhouse（不含內文） | stripe | 738 | 0.15 秒 | 41 KB | 450 KB |
| Lever | spotify | 104 | 1.47 秒 | 129 KB | 944 KB |
| Lever | palantir | 303 | 0.65 秒 | 308 KB | 5,749 KB |
| Ashby | openai | 886 | 0.42 秒 | 1,602 KB | 15,047 KB |
| Ashby | ramp | 185 | 0.22 秒 | 330 KB | 3,289 KB |
| Ashby | notion | 173 | 0.26 秒 | 275 KB | 3,176 KB |
| SmartRecruiters | BoschGroup | 100（共 5,086，需分頁） | 0.36 秒 | 45 KB | 314 KB |

一次 HTTP 請求就能拿到一家公司的全部職缺，不需要瀏覽器、代理或反爬處理。回應標頭沒有速率限制資訊；官方文件也沒有公布讀取端的限額。原始結果在 `data/ats_api_probe.json`。

### 5.3 競品價格

Apify 內（BRONZE 階梯，每 1,000 筆職缺）：

| Actor | MAU | 30 天執行 | 價格 | 類型 |
|---|---|---|---|---|
| fantastic-jobs/career-site-job-listing-api | 1,651 | 166,479 | $12.00 | 自建資料庫＋AI 加值 |
| jobo.world/ats-jobs-api | 360 | 30,426 | $3.10 | 自建資料庫＋AI 加值 |
| factpipe/ats-jobs-feed | 250 | 1,945 | $4.50 | 每日索引＋即時抓取 |
| fantastic-jobs/career-site-job-listing-feed | 245 | 11,429 | $2.00 | 自建資料庫 |
| yugenox/ats-jobs-search | 221 | 1,903 | $2.00 | 即時抓取 |
| pumpkinapi/ats-jobs-scraper | 200 | 213 | $1.80 | 即時抓取 |
| bovi/greenhouse-lever-ashby-job-scraper | 60 | 1,075 | $1.49 | 即時抓取 |

Apify 外（公開定價，來自各家定價頁的搜尋摘要，未逐頁開啟驗證）：

| 供應商 | 公開價格 | 折合每 1,000 筆 |
|---|---|---|
| Fantastic.jobs 官網 | $45／月（5,000 筆）至 $2,800／月（200 萬筆） | $9.00 → $1.40 |
| TheirStack | $19／月（1,500 點）至 $1,399／月（100 萬點），1 點＝1 筆職缺 | $12.67 → $1.40 |
| Coresignal | $49／月（2,500 點） | 約 $19.60 |
| PredictLeads（G2 頁面） | 每次呼叫 $0.04 → $0.01 | $40 → $10 |

價格帶：即時抓取型在 Apify 上是 $1.5–2 / 1,000 筆；有資料庫與加值的是 $3–12。

### 5.4 運算與維護成本、可能收入

見 [UNIT_ECONOMICS.md](UNIT_ECONOMICS.md)。摘要：每 1,000 筆職缺的平台成本估計約 $0.01–0.02，售價 $1.50 時毛利約 79%；維護估計每月 2 小時。收入的不確定性遠大於成本。

---

## 6. 需求不足而先淘汰的 10 個利基

| 利基 | 合計 MAU | 最大 Actor 的 MAU |
|---|---|---|
| 技術堆疊偵測 | 687 | 146（BuiltWith 官方） |
| 開發者生態（GitHub、Hacker News、npm） | 608 | 77 |
| Shopify 商品（products.json） | 577 | 190 |
| 商標／專利（USPTO、EUIPO） | 342 | 62 |
| 學術開放資料（arXiv、OpenAlex、PubMed） | 317 | 80 |
| RSS／Atom | 240 | 70 |
| SEC EDGAR | 177 | 65 |
| 政府健康開放資料（openFDA、NPI） | 120 | 20 |
| 天氣／OpenStreetMap | 116 | 28 |
| Wayback／Common Crawl | 107 | 35 |

這些正是「官方 API、開放資料、低維護」最理想的來源，但 Apify 的買家不在這裡。

---

## 7. 台灣個人開發者：KYC、收款、平台費用

### 7.1 Apify 端（官方文件全文，2026-12-08 讀取）

| 項目 | 規定 | 來源 |
|---|---|---|
| 平台抽成 | 營收的 20% | docs.apify.com/actors/monetize |
| 收益公式 | 0.8 × 營收 − 平台用量成本；只計付費方案用戶 | docs.apify.com/actors/monetize/pricing-and-costs |
| 虧損處理 | 單一 Actor 當月為負時歸零，不會倒扣，也不會向創作者收費 | docs.apify.com/actors/monetize/monthly-payouts |
| KYC | 必須完成才能領款。個人需提供與證件一致的全名、清晰的身分證或駕照照片；條款另列可能要求住址證明與稅務文件 | 同上；Store Publishing T&C 10.1.2 |
| KYC 未完成 | 款項順延；連續 12 個月未通過即沒收 | T&C 10.1.6 |
| 付款時程 | 每月 11 日開立發票、14 日自動核准、21–25 日付款 | monthly-payouts |
| 最低付款額 | PayPal 與 Wise $20；其他方式 $100。未達門檻順延，連續 12 個月未達即沒收 | monthly-payouts；T&C 10.3.2（條款只寫 PayPal $20） |
| 電匯費用 | 由捷克以 SWIFT、SHA 方式匯出，中間行通常扣 $10–50 | monthly-payouts |
| Issue 回應義務 | 14 天內處理，否則可被標為故障 Actor；故障期間不計收益，滿 30 天可下架 | T&C 7.1、8.1、10.2.2 |
| 調價限制 | 漲價或新增付費事件須公告 14 天，每月限一次 | set-up-monetization |
| 禁止事項 | 不得導向 Apify 以外的付款方式 | T&C 10.4.1 |

文件沒有列出 KYC 支援或不支援的國家清單，也沒有提到台灣。**台灣身分證能否通過 Apify 的 KYC，未經驗證**；本階段規定不開戶，無法實測。

### 7.2 台灣端

以下來自官方頁面的搜尋摘要（PayPal 台灣費率頁、玉山銀行 FAQ、財政部、稅務入口網、全國法規資料庫），未逐頁開啟全文。標「未證實」者不可當作事實使用。

**收款**

| 項目 | 內容 | 可信度 |
|---|---|---|
| PayPal 台灣帳戶收境外款 | 可以。台灣帳戶之間的交易自 2015-09-21 起停用，不影響收境外款 | 官方摘要＋新聞 |
| PayPal 收款手續費 | 境外商業付款 4.40% ＋固定費 | 官方費率頁摘要（固定費金額僅第三方資料） |
| 提領 | 經玉山銀行「全球通」。轉成新台幣入玉山台幣帳戶免手續費，最低 NT$100；以美元入玉山外幣帳戶收 2.5% | 玉山 FAQ 摘要 |
| PayPal 換匯加成 | 部落格稱約 4%，與玉山說法不一致 | 未證實 |
| 個人是否需要商業帳戶或統編 | 未找到要求 | 未證實 |
| Wise | 台灣居民可開戶持有餘額；不能持有新台幣；能否取得美元收款帳號未確認 | 部分未證實 |
| SWIFT 匯入手續費 | 玉山：0.05%，最低 NT$200、最高 NT$800 | 玉山 FAQ 摘要 |
| 外匯申報 | 單筆等值 NT$50 萬以上須申報；個人每年累計結匯上限 500 萬美元 | 外匯收支或交易申報辦法 |

實務判斷：月收入 $20–$100 時只有 PayPal 可行（電匯門檻 $100，且會被中間行扣 $10–50）。PayPal 路徑的總損耗約 4.4% 加換匯差。

**稅務**

| 項目 | 內容 | 可信度 |
|---|---|---|
| 所得來源 | 所得稅法第 8 條第 3 款：在境內提供勞務的報酬屬中華民國來源所得，即使付款方在境外。不應申報為海外所得 | 官方 |
| 所得類別 | 最接近的規範是財政部 2025-12-23「個人於網路發表創作或分享資訊課徵綜合所得稅作業規範」（台財稅字第 11404615670 號），將平台分潤列為執行業務收入。**沒有針對軟體開發者的解釋令** | 類別未證實 |
| 申報 | 境外平台不開扣繳憑單，須於每年 5 月自行申報 | 官方 |
| 營業稅起徵點 | 2025-01-01 起：勞務每月 NT$50,000、貨物每月 NT$100,000。當月達標即須辦稅籍登記 | 官方 |
| 小規模營業人稅率 | 月銷售額未達 NT$200,000 者按 1% 查定課徵 | 官方摘要 |
| 外銷勞務零稅率 | 財政部 2025-09-10 令（台財稅字第 11404590640 號）對網紅適用；套用到 Apify 開發者屬類推 | 未證實 |
| 台捷租稅協定 | 存在，2021-01-01 起適用。Apify 將付款歸類為勞務或權利金、是否扣繳，未確認 | 存在為官方；歸類未證實 |

換算：月營業額達 NT$50,000（約 US$1,550）才觸發稅籍登記。以本案的收入預估，G1 階段不會碰到，但所得稅從第一塊錢就要申報。**本節不是稅務意見**；實際領到第一筆款之前，應以國稅局免付費電話或記帳士確認所得類別。

---

## 8. 來源清單（查核日期皆為 2026-12-08）

**直接讀取**
- Apify Store API：`https://api.apify.com/v2/store`、`https://api.apify.com/v2/acts/{id}`
- https://docs.apify.com/actors/monetize.md
- https://docs.apify.com/actors/monetize/pricing-and-costs.md
- https://docs.apify.com/actors/monetize/monthly-payouts.md
- https://docs.apify.com/actors/monetize/set-up-monetization.md
- https://docs.apify.com/actors/monetize/pay-per-event.md
- https://docs.apify.com/legal/store-publishing-terms-and-conditions.md
- https://docs.apify.com/llms.txt（「builders earning over $1M every month」）
- https://apify.com/robots.txt
- https://github.com/lever/postings-api
- ATS 端點實測：boards-api.greenhouse.io、api.lever.co、api.ashbyhq.com、api.smartrecruiters.com

**搜尋摘要（未開啟全文）**
- https://developers.greenhouse.io/job-board.html
- https://developers.ashbyhq.com/docs/public-job-posting-api
- https://developers.smartrecruiters.com/docs/posting-api
- https://docs.recruitee.com/reference/authentication-1
- https://support.personio.de/hc/en-us/articles/29375445597725
- https://fantastic.jobs/about ・ https://theirstack.com/en/pricing ・ https://docs.coresignal.com/pricing ・ https://www.g2.com/products/predictleads-predictleads/pricing
- https://www.paypal.com/tw/webapps/mpp/merchant-fees
- https://www.esunbank.com/zh-tw/about/faq/content?q=paypal%2F024
- https://wise.com/help/articles/2813542/where-do-i-need-to-live-to-hold-money-with-wise
- https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0450009
- https://law-out.mof.gov.tw/LawContent.aspx?id=GL011691 ・ https://law-out.mof.gov.tw/LawContent.aspx?id=GL011639
- https://www.etax.nat.gov.tw/etwmain/tax-info/network-transaction-taxtation-area/q-and-a
- https://www.mof.gov.tw/eng/singlehtml/f48d641f159a4866b1d31c0916fbcc71?cntId=c54816513d7044589374fea926e8032f
- https://help.apify.com/en/articles/8684010-make-money-publishing-your-actors-on-apify-store
- https://apify.com/partners/actor-developers
