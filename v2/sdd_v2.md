# CGB-Engine 循環團購引擎 v2.0 系統設計文件 (SDD)

## 1. 專案概覽
- **程式名稱**：CGB-Engine (Cycle Group Buy Engine)
- **版本**：v2.0
- **一句話描述**：具備**時間戳記追蹤**與**原地修改邏輯**的 CLI 團購管理系統。
- **目標使用者**：專業團購主、辦公室採購窗口。
- **核心價值**：在維持 FIFO 優先權的前提下，提供更靈活的認購修改機制與全局進度監控，確保團購數據的完整性與操作的便利性。

## 2. CLI 指令規格

### `python main.py <command> [arguments]`

| 指令 | 參數 | 說明 | v2.0 變動點 |
|:--- |:--- |:--- |:--- |
| `add-prod` | `name, size, price` | 新增商品項目，系統自動分配 ID | 無變動 |
| `demand` | `pid, user, qty` | 提交認購意願，計算循環箱數進度 | **新增**：重複認購攔截邏輯 |
| `update-demand`| `pid, user, qty` | **修改認購數量** | **新增指令**：維持原始優先序 |
| `status` | `pid` | 查看商品目前累計認購數與循環百分比 | 無變動 |
| `summary` | (無) | **全商品總覽** | **新增指令**：標示成團狀態 `[★]` |
| `report-prod` | `pid` | **採購單**：計算整箱採購量並分配名單 | 無變動 |
| `report-user` | `user` | **取貨單**：計算特定客戶獲配清單 | 無變動 |
| `delete-prod` | `pid` | 刪除商品及其關連之所有認購紀錄 | 無變動 |
| `cancel-demand`| `pid, user` | 取消特定使用者對該商品的認購需求 | 無變動 |
| `clear` | `--force` (可選) | 重置資料庫，清空所有存檔內容 | **新增**：`--force` 旗標跳過確認 |

## 3. 核心業務邏輯與資料模型

### 核心規則：原地修改與優先權維持 (In-place Update)
- **FIFO 永久性**：使用者的優先權由其第一次提交 `demand` 的順序決定。
- **修改邏輯**：執行 `update-demand` 時，系統僅修改該筆紀錄的 `qty` 數值，不移動其在資料序列中的位置，確保排序權重不變。
- **重複防止**：系統禁止對同一商品進行多次 `demand`，強制使用者透過 `update-demand` 異動以維護資料一致性。

### 資料模型
#### Product
- `id`: int (PK, 自動遞增)
- `name`: str (商品名稱)
- `pack_size`: int (每箱入數，成團基數)
- `price`: int (單價)

#### Demand
- `user`: str (使用者名稱)
- `pid`: int (關連商品 ID)
- `qty`: int (認購數量)
- **`timestamp`**: str (**v2.0 新增**，格式：`YYYY-MM-DD HH:MM:SS`)

## 4. 模組架構

```mermaid
graph TD
    A[main.py: CLI Entry] --> B[storage.py: JSON Repository]
    A --> D[models.py: Domain Logic]
    B --> C[(storage.json)]
    D -->|計算分配/進度| A
    
    subgraph v2_Enhancement
    E[Duplicate Checker]
    F[In-place Modifier]
    G[Global Aggregator]
    end
    
    A --> E
    A --> F
    A --> G
```
## 5. 必要新增章節①：Mermaid 流程圖
以下呈現 update-demand 的核心處理流程，強調如何在不更動索引 (Index) 的情況下完成數據更新。
```mermaid
sequenceDiagram
    participant U as User
    participant M as Main (CLI)
    participant S as Storage (DAO)
    participant DB as storage.json

    U->>M: 執行 update-demand 1 Alice 20
    M->>S: 呼叫 update_demand_qty(pid, user, qty)
    S->>S: 遍歷 demands 列表
    alt 找到匹配的 (pid, user)
        S->>S: 直接更新該位置的 qty 數值
        S->>DB: 執行 save() 寫入檔案
        M-->>U: ✅ 更新成功 (優先序不變)
    else 找不到紀錄
        M-->>U: ❌ 錯誤：找不到原始紀錄
    end
```
## 6. 必要新增章節②：向下相容性說明 (Backward Compatibility)
資料層相容 (Data Layer)
- Schema-on-Read：v2.0 的載入邏輯在讀取 v1.0 產出的 storage.json 時，若發現 Demand 紀錄缺少 timestamp 欄位，會自動補足預設值（如 "N/A"），確保讀取過程不會崩潰。

- 自動升級：當使用者在 v2.0 環境下執行寫入操作（如更新數量）時，系統會自動將該筆資料以包含時間戳記的新格式儲存。

介面層相容 (Interface Layer)
- 指令繼承：v2.0 完整保留並支持所有 v1.0 的指令名稱與參數結構。

- 行為一致性：原本在 v1.0 撰寫的自動化腳本或批次檔，在不修改內容的情況下，於 v2.0 仍能產出相同的結果。

## 7. 錯誤處理規格 (v2.0 增補)

針對 v2.0 新增的業務邏輯，系統擴展了以下錯誤處理機制，確保資料操作的安全性與一致性：

| 情境 | 預期行為 | 退出碼 | 備註 |
| :--- | :--- | :--- | :--- |
| **重複認購攔截** | 輸出 `⚠️ 使用者 {user} 已有認購紀錄，請使用 update-demand 修改。` | 1 | 防止同一使用者對同一商品產生多筆獨立需求 |
| **修改不存在紀錄** | 輸出 `❌ 找不到原始認購紀錄` | 1 | 執行 `update-demand` 時若資料庫無對應 (pid, user) 組合 |
| **負數或零值限制** | 輸出 `❌ 錯誤: 認購數量必須大於 0` | 1 | 針對 `demand` 與 `update-demand` 的數量校驗 |
| **無效商品 ID** | 輸出 `❌ 錯誤: 找不到商品 ID {pid}` | 1 | 認購時指向不存在的商品 |
| **自動化腳本支援** | 使用 `clear --force` 時直接重置，不中斷程序 | 0 | 針對 CI/CD 或批次測試環境優化 |

---

## 8. 測試案例 (v2.0 驗證基準)

本章節定義了驗證 v2.0 核心功能是否達標的具體測試路徑。

| # | 輸入指令 | 預期輸出 / 關鍵行為 | 通過條件 (Validation) |
| :--- | :--- | :--- | :--- |
| **1** | `demand 1 Alice 6` | `✅ Alice 認購成功` | 檢查 `storage.json` 確認該紀錄已自動產生 `timestamp` 欄位 |
| **2** | `demand 1 Alice 2` | `⚠️ 使用者 Alice 已有認購紀錄...` | 系統成功擋下重複認購，未產生冗餘資料 |
| **3** | `update-demand 1 Alice 15` | `✅ 已更新 Alice 的認購數量為 15` | 執行 `status 1` 驗證 Alice 的排序依然維持在隊列首位 (FIFO 維持) |
| **4** | `summary` | 輸出包含 `ID`, `商品名稱`, `進度` 及 `[★]` 標籤 | 驗證系統能一次性彙整所有商品的循環箱數達成率 |
| **5** | `clear --force` | `🧹 已清除 X 項商品、Y 筆認購。` | 系統無須彈出確認視窗 (y/n) 即可完成資料重置 |
| **6** | `status 1` (載入 v1 資料) | 正常顯示進度，不發生崩潰 | 驗證向下相容邏輯：成功處理缺少 `timestamp` 的舊版 JSON 紀錄 |
