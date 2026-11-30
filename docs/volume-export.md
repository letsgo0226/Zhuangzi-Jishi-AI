# 分冊輸出 v0.5（開發候選）
使用既存 state/sources 與 state/translations，不連網、不匯入新底本、不改動原文或覆核標記。
```sh
python export_volumes.py --state /path/to/edition-state --out /path/to/new-export
```
四個子目錄 inner、outer、misc、all 各自包含 HTML、PDF、進度與待譯佇列，根目錄 volumes.json 彙整缺篇與覆蓋狀態。上冊包含四序錄與內篇七篇；中冊外篇十五篇；下冊雜篇十一篇。缺篇列於目錄，不能冒充全書完成。所有內容仍是初稿。
使用 --html-only 可測試分冊，不輸出 PDF。拒絕將測試樣本當正式來源、拒絕覆寫非空輸出。分冊覆蓋完整不等於古注疏完整、正確注音或學術校訂完成。此分支尚未併入 PR #1，須先驗證。
