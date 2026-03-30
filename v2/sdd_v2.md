# 團購認購管理引擎 (CGB-Engine) 專案紀錄

## 1. 專案簡介

### v1.0 的功能描述與設計動機
v1.0 的核心目標是建立一個強健的 **FIFO (First-In-First-Out) 認購原型**。設計動機源於解決辦公室團購中「誰先下單誰先得」的公平性問題。透過簡單的 CLI 介面，實現了商品上架、認購登記與基本的成箱進度計算，為後續的自動化採購分配奠定基礎。

### 從 v1.0 到 v2.0 的演化摘要
v2.0 轉向了「產品化」與「資料完整性」的強化。演化重點包含：
* **資料追蹤**：引入時間戳記（Timestamp）以確保審計追蹤。
* **操作靈活性**：新增 `update-demand` 解決「改單即失去優先權」的使用者痛點。
* **全局決策**：提供 `summary` 視覺化報表，讓團購主能一目了然所有商品的成團狀態。

---

## 2. v1.0 設計決策 (Design Decisions)

在開發 v1.0 時，即便當時需求尚未明確，我仍預先考量了系統的**前瞻性（Forward-Looking Design）**：

* **資料存取層分離 (`storage.py`)**：
    * **決策**：不將 JSON 讀寫寫在 `main.py`，而是獨立出 `JSONStorage` 類別。
    * **技術理由**：這是一種 DAO (Data Access Object) 模式的實踐。這讓 v2.0 在新增「修改」與「清除」邏輯時，只需在 Storage 層擴充方法，而不必改動業務邏輯，維持了代碼的整潔。
* **模型類別化 (`models.py`)**：
    * **決策**：使用 `dataclass` 定義 `Product`、`Demand` 與 `Order`。
    * **技術理由**：相對於直接操作字典（Dict），物件化結構讓進度計算（`get_progress`）能封裝在模型內部。v2.0 擴充時間戳記欄位時，也只需在 `Demand` 類別新增一個變數即可。
* **預留 `Order` 模型**：
    * **決策**：在 v1.0 即定義了 `Order` 類別。
    * **技術理由**：預判系統終將走向「結帳」與「分配」階段，保留此結構方便日後實作「採購單」與「取貨單」的實體映射。
* **使用 `argparse` 的 `subparsers` 結構**：
    * **決策**：採用子指令（Command-based）設計。
    * **技術理由**：這種設計允許系統無限增加新功能（如 v2.0 的 `summary`）而不會導致參數衝突，確保了 CLI 介面的可擴展性。

---

## 3. v2.0 實作說明

### 需求映射與 SDD 實作
在閱讀 `requirements_v2.md` 後，我將客戶痛點映射至系統邏輯：
* **重複認購攔截**：在 `demand` 流程中加入 `any()` 條件判斷，確保資料唯一性。
* **原地修改 (In-place Update)**：在 `storage.py` 中透過 index 定位修改，而非先刪後增，物理性地保證了 JSON 陣列中的順序，達成 **FIFO 優先權維持**。

### 非顯而易見的實作選擇
* **視覺化標記邏輯**：在 `summary` 中，透過 `res['is_full']` 判斷是否顯示 `[★ 可成團]`。
    * **選擇原因**：將「業務規則（滿一箱）」與「視覺呈現（星星符號）」分離，未來若要更改標記符號（例如改成顏色顯示），只需修改一行 Print 邏輯。

---

## 4. 向下相容性設計 (Backward Compatibility)

為了確保系統從 v1.0 平滑演進至 v2.0，本專案在指令集上採取了「全相容增量更新」策略。

### 完整指令集與相容性矩陣

| 分類 | 指令範例 | 功能說明 | v2.0 變更點 | 相容性 |
| :--- | :--- | :--- | :--- | :--- |
| **商品管理** | `add-prod <name> <size> <price>` | 新增商品，自動分配 ID | 無變更 | ✅ |
| | `delete-prod <pid>` | 刪除商品及其所有認購 | 無變更 | ✅ |
| **認購操作** | `demand <pid> <user> <qty>` | 提交認購意願 | **新增：** 重複認購攔截 | ✅ |
| | `update-demand <pid> <user> <qty>` | 修改現有認購數量 | **新增指令：** 維持優先序 | 🆕 |
| | `cancel-demand <pid> <user>` | 取消特定使用者的認購 | 無變更 | ✅ |
| **報表輸出** | `status <pid>` | 查看單一商品進度 | 無變更 | ✅ |
| | `summary` | **全商品總覽** | **新增指令：** 標示成團狀態 | 🆕 |
| | `report-prod <pid>` | 採購單：計算整箱量 | 無變更 | ✅ |
| | `report-user <user>` | 取貨單：計算個人獲配 | 無變更 | ✅ |
| **系統維護** | `clear` | 重置資料庫 | **優化：** 支援 `--force` 旗標 | ✅ |

### 破壞性變更 (Breaking Changes)
> **本版本無 Breaking Changes。**
> v2.0 完整保留了 v1.0 的所有 CLI 進入點。原本的自動化指令腳本在不經修改的情況下均可於 v2.0 環境中正常執行。

### 遷移策略 (Migration Strategy)
- **資料自動升級 (Schema-on-Read)**：v2.0 在讀取不含 `timestamp` 的 v1.0 JSON 資料時，會自動補齊預設值。
- **原地遷移 (In-place Migration)**：無需執行額外的 `migrate.py` 腳本。當使用者執行任何寫入指令（如 `demand` 或 `update-demand`）時，資料會自動以包含時間戳記的新格式儲存回 `storage.json`。

---

## 5. 架構演化比較

| 面向 | v1.0 (基礎版) | v2.0 (演化版) |
| :--- | :--- | :--- |
| **資料模型** | 靜態屬性 | 增量屬性 (新增 Timestamp) |
| **資料完整性** | 無檢查 | 嚴格攔截重複認購 |
| **報表深度** | 單一商品查詢 (`status`) | 全局狀態掃描 (`summary`) |
| **FIFO 維持** | 僅靠新增順序 | 支援原地數量更新不更動優先序 |

---

## 6. 環境需求與執行方式

### 執行環境
* Python 3.10+
* 標準庫：`argparse`, `json`, `dataclasses`

### 測試指令集 (v2.0)
```bash
# 1. 進入 v2 資料夾
cd v2/

# 2. 清空資料庫並新增商品 (驗證 --force)
python main.py clear --force
python main.py add-prod 咖啡 10 150

# 3. 認購商品 (驗證重複檢查)
python main.py demand 1 Alice 5
python main.py demand 1 Alice 5   # 此行應被攔截

# 4. 修改數量 (驗證優先序不變)
python main.py update-demand 1 Alice 15

# 5. 全局總覽 (驗證視覺化標記)
python main.py summary
```

---

## 7. 已知限制與未來改進方向 (v3.0)
目前限制
* 併發控制：目前使用 JSON 檔案存取，不支援多使用者同時寫入。
* 分頁處理：當商品數量極大時，summary 輸出會過長。

v3.0 展望
* 資料庫遷移：從 JSON 轉向 SQLite 存儲，提供 ACID 事務支持。
* API 化：整合 FastAPI，讓系統能從 CLI 擴展至 Web 與 Mobile App。
* 智慧分配邏輯：實作 v1 預留的 Order 類別，根據庫存自動計算「候補名單」。

---

## Mermaid 流程圖
### 系統架構圖（Architecture Diagram）
```mermaid
graph TD
    A[CLI Input] --> B{Command Parser}
    B -->|demand| C[Duplicate Check]
    B -->|update-demand| D[In-place Update]
    B -->|summary| E[Global Progress Aggregator]
    B -->|clear --force| F[Direct Reset]
    
    C --> G[(JSON Storage)]
    D --> G
    E --> G
    F --> G
    
    subgraph "Data Integrity"
    G --> H[Timestamping]
    G --> I[FIFO Order Preserved]
    end
```

### 核心功能流程圖（Sequence / Flowchart）
```mermaid
sequenceDiagram
    participant U as User (CLI)
    participant M as Main Logic
    participant S as Storage
    participant DB as storage.json

    U->>M: 執行 update-demand <pid> <user> <qty>
    M->>S: 呼叫 update_demand_qty()
    S->>S: 遍歷 demands 列表尋找匹配項
    alt 找到匹配項
        S->>S: 原地更新 qty 屬性 (Index 不變)
        S->>DB: 執行 save() 寫入檔案
        M-->>U: 回傳 ✅ 更新成功
    else 找不到匹配項
        M-->>U: 回傳 ❌ 錯誤：找不到紀錄
    end
```