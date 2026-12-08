# 產品開發需求｜ATS Jobs Watchlist（v1）

狀態：規格。本階段不開戶、不部署、不上架。
依據：[MARKET_RESEARCH.md](MARKET_RESEARCH.md) 第 5 節、[UNIT_ECONOMICS.md](UNIT_ECONOMICS.md)。

---

## 1. 一句話

給一份公司名單，從各公司 ATS 的官方公開職缺 API 取回職缺，並在排程執行時只回報新增、變更與關閉的職缺。

## 2. 目標用戶與使用情境

| 用戶 | 情境 | 使用頻率 |
|---|---|---|
| 招募公司、獵頭 | 追蹤目標客戶公司開了哪些新職缺 | 每日排程 |
| 垂直求職網站 | 把特定產業公司的職缺匯入自己的網站 | 每日或每小時 |
| B2B 業務團隊 | 以「某公司開始招某類職位」作為開發訊號 | 每日或每週 |
| 研究與分析 | 追蹤某批公司的招募量變化 | 每週 |

不做：求職者個人用途、聯絡人或 Email 擷取、AI 推論欄位。

## 3. 與現有競品的差異

龍頭的 Issue 集中在「推導出來的欄位不正確」「篩選失效」「同樣輸入回傳固定結果」。v1 的定位是窄而可驗證：

1. **只用官方公開端點。** 不碰 Workday 與任何需要瀏覽器的徵才頁。
2. **不做 AI 推論。** 每個欄位都能對回來源 API 的原始欄位；正規化只用固定規則，並保留原值。
3. **關閉職缺偵測。** 增量模式輸出 `closed` 事件與該職缺的開放天數。26 個主要競品中只有 5 個提到關閉或移除。
4. **不靠自建資料庫。** 狀態存在使用者自己的 key-value store，沒有需要付費維運的後端。

誠實的限制：26 個主要競品中已有 9 個提供增量模式，所以「增量」本身不是獨家。能否勝出取決於正確性與穩定度，這只能上架後驗證。

## 4. 資料來源（v1 範圍）

| ATS | 端點 | 驗證 | v1 |
|---|---|---|---|
| Greenhouse | `GET https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true` | 無 | 做 |
| Lever | `GET https://api.lever.co/v0/postings/{site}?mode=json`（歐洲：`api.eu.lever.co`） | 無 | 做 |
| Ashby | `GET https://api.ashbyhq.com/posting-api/job-board/{name}?includeCompensation=true` | 無 | 做 |
| Personio | `GET https://{company}.jobs.personio.de/xml` | 無 | 做 |
| SmartRecruiters | `GET https://api.smartrecruiters.com/v1/companies/{id}/postings` | 官方文件說法矛盾 | 條款確認後才做，並移除 `creator` |
| Workable、Recruitee、Teamtailor、Workday | — | 無官方公開端點，或即將要求金鑰 | 不做 |

**開工前置條件**：讀完 Greenhouse、Lever、Ashby、Personio 四家的 API 條款與服務條款全文，確認沒有禁止第三方自動存取或再散布的條文。任何一家有禁止條文就把它移出範圍。這項在 G0 沒有完成。

## 5. 輸入

```json
{
  "companies": [
    { "ats": "greenhouse", "token": "stripe" },
    { "url": "https://jobs.lever.co/spotify" },
    { "url": "https://jobs.ashbyhq.com/ramp" }
  ],
  "mode": "snapshot",
  "includeDescription": true,
  "filters": {
    "titleIncludes": ["engineer"],
    "titleExcludes": ["intern"],
    "locationsInclude": [],
    "remoteOnly": false
  },
  "watchlistId": "default",
  "maxJobs": 10000
}
```

| 欄位 | 說明 |
|---|---|
| `companies` | 必填。可給 `{ats, token}`，或給徵才頁網址，由網址樣式辨識 ATS。v1 只認四家的標準網域，不抓取任意公司官網 |
| `mode` | `snapshot`：回傳目前所有開放職缺。`delta`：只回傳與上次執行相比的變化 |
| `includeDescription` | 關閉時 Greenhouse 回應約為 1/12 大小 |
| `filters` | 僅對標題、地點、遠端旗標做字串比對 |
| `watchlistId` | 增量模式的狀態命名空間，讓同一用戶可維護多份名單 |
| `maxJobs` | 計費上限保護；另須遵守平台的每次執行最高費用設定 |

## 6. 輸出

### 職缺記錄

| 欄位 | 型別 | 說明 |
|---|---|---|
| `event` | `listed`／`new`／`updated`／`closed` | 快照模式一律 `listed` |
| `job_id` | string | `{ats}:{company}:{來源 id}` |
| `ats`、`company_token`、`company_name` | string | |
| `title` | string | 原文 |
| `department`、`team` | string 或 null | |
| `locations` | string[] | 原文 |
| `country_codes` | string[] | 僅在來源提供或可由固定對照表判定時填入 |
| `workplace_type` | `onsite`／`hybrid`／`remote`／null | 僅取來源的結構化欄位，不從內文猜 |
| `employment_type` | string 或 null | |
| `salary_min`、`salary_max`、`salary_currency`、`salary_period` | 數字／string／null | 僅取來源的結構化薪資欄位（Ashby、Greenhouse pay transparency） |
| `description_html`、`description_text` | string | `includeDescription` 為真時 |
| `job_url`、`apply_url` | string | |
| `published_at`、`updated_at` | ISO 8601 或 null | 來源值 |
| `first_seen_at`、`last_seen_at`、`closed_at` | ISO 8601 | 本工具觀察到的時間；`closed_at` 為首次發現消失的執行時間 |
| `days_open` | 整數 | 僅 `closed` 事件 |
| `changed_fields` | string[] | 僅 `updated` 事件 |
| `source_raw` | object | 來源原始記錄，可用開關關閉 |

### 公司摘要（第二個 dataset，不另計費）

每家公司一列：`open_jobs`、`new_since_last_run`、`closed_since_last_run`、`by_department`、`fetch_status`、`fetched_at`。

### 個資處理

- 移除來源中的人名欄位（SmartRecruiters `creator` 等）。
- 預設對 `description_text` 遮蔽 Email 與電話樣式；可由使用者關閉。
- 不輸出任何招募人員或用人主管資訊。

## 7. 功能需求

| 編號 | 需求 |
|---|---|
| F1 | 每家公司單次請求取回全部職缺；SmartRecruiters 類需分頁者依 `totalFound` 取完 |
| F2 | 並行上限 10；同一主機間隔至少 100 毫秒；收到 429 或 5xx 時指數退避，最多重試 3 次 |
| F3 | 單一公司失敗不中斷整體執行；在公司摘要標示 `fetch_status` |
| F4 | 增量狀態以 `{watchlistId}` 為鍵，整批存成一筆 key-value 記錄（只存 `job_id` 與內容雜湊），不逐公司寫入 |
| F5 | 某家公司本次抓取失敗時，不得把它的職缺判定為 `closed` |
| F6 | 公司 token 不存在（404）時回報 `not_found`，不計費 |
| F7 | 先推送資料再計費；達到使用者設定的最高費用時乾淨結束並寫明狀態訊息 |
| F8 | 免費方案用戶不設隱藏限制；若有限制必須寫在 README 與輸入說明 |
| F9 | 自訂 User-Agent，註明工具名稱與聯絡方式 |

## 8. 非功能需求

| 項目 | 目標 |
|---|---|
| 執行成功率 | ≥ 99.5%（利基中位數為 99.8%） |
| 100 家公司的快照 | 60 秒內完成 |
| 記憶體 | 512 MB；單家回應解壓後可達 15 MB，須串流處理或限制並行 |
| 相依 | 僅 HTTP 用戶端與 Apify SDK；不使用瀏覽器與代理 |
| 權限 | Limited permissions（使 AI agent 付費流程可用） |
| 測試 | 每個 ATS 各一份錄製回應的解析測試；差異比對的單元測試（新增、變更、關閉、抓取失敗不誤判） |
| 監控 | 每日排程對 4 家固定公司做煙霧測試，失敗時 Email 通知 |

## 9. 計價

見 UNIT_ECONOMICS.md 第 2 節。事件：`job-result`、`job-change`、`board-checked`。不收啟動費。不把平台用量轉嫁給用戶（會降低品質分數）。

## 10. 上架素材

- 標題含主要關鍵字：`Greenhouse, Lever & Ashby Jobs`、`New & Closed Jobs Monitor`。
- README 首段寫清楚：資料來源是官方公開 API、不支援 Workday、沒有 AI 推論欄位。
- 提供兩個範例輸入（快照、增量）與輸出範例。
- 輸入與輸出結構完整定義（影響 Store 品質分數）。

## 11. 不做的事（v1）

Workday 與任意公司官網、職缺全文搜尋資料庫、公司資料加值（人數、產業、募資）、AI 摘要與技能擷取、聯絡人資訊、自有網站或獨立 API、任何付費的外部服務。

## 12. 驗收條件

1. 四個 ATS 各 5 家公司的快照結果，職缺數與各公司徵才頁一致。
2. 連續兩次增量執行、來源無變化時，輸出 0 筆 `job-change`。
3. 模擬來源移除一筆職缺，下一次執行輸出一筆 `closed` 且 `days_open` 正確。
4. 模擬一家公司回傳 500，該公司不產生任何 `closed`，執行狀態仍為成功。
5. 100 家公司快照的平台成本實測不超過 $0.05（模型估計為 $0.019）。
6. 輸出中找不到來源的人名欄位。

## 13. 後續（僅在 G1 達標後）

擴展為獨立 API 的前提是 DECISION.md 的第 90 天門檻達成。屆時再評估是否自建索引；那會產生持續的主機費用，不屬於零成本階段。
