# CGB-Engine 循環團購引擎 v1.0 SDD

## 1. 專案概覽
- **程式名稱**：CGB-Engine (Cycle Group Buy Engine)
- **版本**：v1.0
- **一句話描述**：具備優先權配額分配與採購截斷邏輯的 CLI 團購管理系統。
- **目標使用者**：專業團購主、辦公室採購窗口。
- **核心價值**：自動計算「箱/件」循環進度，並依「先到先得」原則處理未滿大單位之殘餘需求，簡化拆單與對帳難度。

## 2. CLI 指令規格

### `python main.py <command> [arguments]`

| 指令 | 參數 | 說明 | 範例 |
|---|---|---|---|
| `add-prod` | `name, size, price` | 新增商品項目，系統自動分配 ID | `add-prod 蛋黃酥 10 50` |
| `demand` | `pid, user, qty` | 提交認購意願，計算循環箱數進度 | `demand 1 Alice 6` |
| `status` | `pid` | 查看商品目前累計認購數與循環百分比 | `status 1` |
| `report-prod`| `pid` | **採購單**：計算整箱採購量並分配優先權名單 | `report-prod 1` |
| `report-user`| `user` | **取貨單**：計算特定客戶所有成功獲配的清單 | `report-user Alice` |
| `delete-prod`| `pid` | 刪除商品及其關連之所有認購紀錄 | `delete-prod 1` |
| `cancel-demand`| `pid, user` | 取消特定使用者對該商品的認購需求 | `cancel-demand 1 Alice` |
| `clear` | (無) | 重置資料庫，清空所有存檔內容 | `clear` |

## 3. 核心業務邏輯與資料模型

### 核心規則：優先權配額分配 (Quota Allocation)
系統遵循 **「未滿完整大單位不列入購買」** 原則：
- **採購計算**：實際採購量為總需求量除以箱入數後的整數倍（Floor Division）。
- **分配原則**：採購額度依需求提交順序（FIFO）進行分配。
- **優先權**：早下單者優先獲得配額；若配額耗盡，晚下單者將標記為「未成團」或僅獲得部分配額。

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
- `status`: str (預設為 pending)

## 4. 模組架構

```mermaid
graph TD
    A[main.py: CLI Entry] --> B[storage.py: JSON Repository]
    A --> D[models.py: Domain Logic]
    B --> C[(storage.json)]
    D -->|計算分配| A
```
## 5. 錯誤處理規格

| 情境 | 預期行為 | 退出碼 |
| :--- | :--- | :--- |
| **參數數量不足** | 輸出 `❌ 錯誤: 參數不足` 並顯示 Help 指令範例 | 1 |
| **數值輸入格式錯誤** | 輸出 `❌ 錯誤: ID 與數量必須為數字` | 1 |
| **找不到商品 ID** | 輸出 `❌ 錯誤: 找不到商品 ID {pid}` | 1 |
| **不合法的正數限制** | 輸出 `❌ 參數格式錯誤: 數值必須為正數` (針對箱入數或單價) | 1 |
| **認購數量異常** | 輸出 `❌ 錯誤: 認購數量必須大於 0` | 1 |
| **非預期系統錯誤** | 輸出 `❌ 發生非預期錯誤: {error_message}` | 1 |

## 6. 測試案例 (驗證基準)

| # | 輸入指令 | 預期輸出 / 關鍵行為 | 通過條件 (Validation) |
| :--- | :--- | :--- | :--- |
| 1 | `add-prod 蛋黃酥 10 50` | `✅ 成功上架: 蛋黃酥 (系統分配 ID: 1)` | stdout 包含 "成功上架" 且 ID 為 1 |
| 2 | `demand 1 Alice 6` | `📊 目前總計: 6 (第 1 箱進度: 60.0%)` | 輸出進度為 60.0% |
| 3 | `demand 1 Bob 6` | `📊 目前總計: 12 (第 2 箱進度: 20.0%)` | 輸出總計為 12 且進入第 2 箱 |
| 4 | `report-prod 1` | `✅ 實際採購: 10 件` <br> `[01] | Alice | 6 | 6 | ✅ 成功` <br> `[02] | Bob | 6 | 4 | ⚠️ 部分` | 實際採購量截斷為 10，且 Bob 僅獲配 4 |
| 5 | `report-user Bob` | `蛋黃酥 | 6 | 4 | $200` | 顯示 Bob 的實際獲配數量為 4，金額為 200 |
| 6 | `cancel-demand 1 Alice` | `✅ 已取消 Alice 對商品 1 的認購。` | 再次執行 report-prod 時 Alice 不在名單中 |
| 7 | `clear` | `🧹 資料已重置` | 確認 storage.json 檔案被移除或清空 |