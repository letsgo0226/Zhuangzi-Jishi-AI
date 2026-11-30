# v0.12 全書純注音研讀初稿
將現代注音版與白話譯註版分開，保留古注疏及考證全文與原次序，不等待 AI 翻譯。每篇章在單一 Chromium 程序內獨立排版，再合併成上、中、下三冊及全本。逐列還原、ruby 字數、合併頁數及三冊首末頁可光柵化均須檢查；沒有逐頁視覺人工審查或多音字校訂。
本機 Ubuntu 可按下列方式產出私人研讀初稿（需網路、相依套件及足夠儲存空間，不需 AI 權重）：
```sh
sudo apt-get install -y icu-devtools fonts-noto-cjk poppler-utils python3-venv
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install --with-deps chromium
.venv/bin/python phonetic_edition.py --local-draft-only --out my-reading-draft --summary my-reading-summary.json
```
輸出目錄必須全新，缺篇不生成該合訂冊。產出包括逐篇 HTML/PDF、inner.pdf、outer.pdf、misc.pdf、all.pdf。頁碼按篇獨立，合併後不重新編號。正式發布前須獨立確認個別電子底本權利及校訂。GitHub CI 僅公開統計，不公開 PDF、HTML 或來源文字；不修改正式排程及 PR 合併狀態。若 CI 超時或失敗，保存已完成篇章統計（若有）。