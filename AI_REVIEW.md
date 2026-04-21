# AI 評分回饋

**github_id**: `lo-03`　|　**應用類別**: group_buying_management

## 評分結果

| 項目 | 分數 |
|------|------|
| **最終分數（校準後，[60,100]）** | **93.4** |
| 加權原始總分（融合兩模型，0–105） | 87.65 |
| 創新度（權重 15） | 80.0 |
| SDD v1 品質（權重 10） | 81.0 |
| 細節完成度（權重 5） | 76.0 |
| 需求匹配（權重 20） | 90.5 |
| v2 完整度（權重 20） | 85.0 |
| 向下相容（權重 20） | 88.5 |
| 驚喜度（權重 15） | 73.0 |

## 雙模型評分（Sonnet 4.6 × GPT-5.4 mini）

- **Claude Sonnet 4.6**: 82.60　（raw_weighted / 105）
- **OpenAI GPT-5.4 mini**: 92.70　（raw_weighted / 105）
- **兩模型差距**: 10.10

## Phase 1 評語（v1.0 SDD + CLI 實作）

### 創新度（權重 15）
- **Sonnet (72 分)**: 同屬 data_converter/group_and_casting_mgmt，但 CGB-Engine 實作 FIFO 優先權配額截斷（Floor Division + 殘餘分配）並提供 report-prod/report-user 雙維度報表，超越同類多數純 CRUD；DAO+dataclass 分離（Product/Demand/Order）與 Schema-on-Read 遷移策略亦屬前瞻，惟仍缺排程與並發控制，未達高 anchor 水準。
- **GPT (88 分)**: CGB-Engine 雖屬 group_buying_management，但更貼近 data_converter 的「資料聚合/查詢/報表匯出」；相較 anchor 具 FIFO 配額、Schema-on-Read、report-prod/report-user，已超越單純轉換。

### SDD v1 品質（權重 10）
- **Sonnet (78 分)**: SDD v1 具 10 節（sdd_v1_section_count=10），含概覽、CLI 規格表、資料模型、Mermaid 架構圖（4 節點）、錯誤處理表、測試案例表，結構完整；CLI 指令表含 8 條命令且有範例；惟 Mermaid 僅 1 張且只顯示模組關係，缺序列圖；資料模型未列 Order 的完整欄位。
- **GPT (84 分)**: v1 SDD 六章齊全，含 2 節 CLI、3 節資料模型、1 Mermaid 圖；指令 add-prod/status/report-prod/report-user/cancel-demand 規格清楚，測試 1–7 可執行。

### 細節完成度（權重 5）
- **Sonnet (74 分)**: 測試案例共 7 條（≥5），覆蓋正常流程、部分配額、取消、清空等邊界；錯誤處理表列 6 種情境含退出碼；main.py 行為與 SDD §2 CLI 規格一致；但 `report-prod`/`report-user` 未列入測試案例表，clear 指令未指定退出碼，SDD §3 Order 模型欄位留空。
- **GPT (78 分)**: 規格與 main.py 大致一致，錯誤處理列出 6 種；但 report-user 的金額/獲配欄位描述略有歧義，clear 需互動確認，且邊界測試未涵蓋無商品、0 需求與多商品情境。

## Phase 2 評語（v2.0 SDD + 向下相容實作）

### 需求匹配（權重 20）
- **Sonnet (88 分)**: 四大需求均有對應實作：需求1時間戳記（Demand.timestamp + Schema-on-Read）、需求2 update-demand與重複攔截（main.py demand/update-demand區塊）、需求3 summary指令（含[★]標示）、需求4 clear --force（clear_cmd.add_argument）。report-prod未實作時間戳記於輸出中（驗收標準1要求顯示），report-prod配額分配輸出略簡，扣少量分。
- **GPT (93 分)**: README.md §3-§6 與 v2/main.py 已涵蓋 timestamp、update-demand、summary、clear --force；僅缺明確驗證 report-prod/report-user 顯示 timestamp 的程式證據。

### v2 完整度（權重 20）
- **Sonnet (82 分)**: sdd_v2.md含2種Mermaid（graph TD + sequenceDiagram）、向下相容章節（§6）、錯誤處理（§7）、測試案例（§8），章節齊全12節。README含6大章節含環境需求與執行指令集可重現。略扣：report-prod timestamp輸出於README測試指令未驗證，sdd_v2 §3 Demand模型未標 timestamp default值。
- **GPT (88 分)**: v2/sdd_v2.md 含兩種 Mermaid（§4、§5）與向下相容（§6）；README.md §1-§7 六大章節齊，但環境需求/執行未完全對應 requirements_v2.md 驗收細節。

### 向下相容（權重 20）
- **Sonnet (85 分)**: v1_commit_after_deadline=false，不觸發硬規則。sdd_v1 §6測試案例：add-prod輸出格式相容(✅成功上架)，demand改變行為（v2加重複攔截，v1案例2 Alice demand應成功），cancel-demand、clear指令均保留。report-prod分配輸出格式略差異（v2輸出更簡）。Schema-on-Read在storage.py實作，舊json不崩潰。整體向下相容良好，僅report-prod輸出格式稍有差異。
- **GPT (92 分)**: scan.v1_commit_after_deadline=false，故非 0。README.md §4 宣稱保留 v1 指令，v2/main.py 也保留舊指令與 schema-on-read 說明，惟缺實測佐證。

### 驚喜度（權重 15）
- **Sonnet (62 分)**: README §7提出v3.0展望（SQLite/FastAPI/Order候補名單），sdd_v2詳列錯誤處理矩陣含退出碼規格，summary視覺化標記與業務規則分離設計值得肯定。但無額外自動化測試、效能分析或觀測性工具，驚喜程度中等。
- **GPT (84 分)**: README.md §2-§5 與 v2/sdd_v2.md §3 提出 DAO、dataclass、Order 預留、Schema-on-Read、In-place Update，屬超出需求的前瞻設計，具加分價值。

---
*評分模型：claude-sonnet-4-6 × gpt-5.4-mini · 融合方式：兩模型 raw_weighted 平均後 rescale 到 [60, 100]*