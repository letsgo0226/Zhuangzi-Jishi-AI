# 莊子集釋全本編纂原型 v0.1

全本目標：四序錄、內篇七篇、外篇十五篇、雜篇十一篇，以及郭象注、成玄英疏、陸德明音義、郭慶藩考證。現為注音與 PDF 生成原型，不是全譯本。

候選底本：https://ancient-china-books.github.io/zhuangzijishi/ 。參照數位經典 https://www.chineseclassic.com/content/438 、維基文庫 https://zh.wikisource.org/wiki/莊子集釋 、教育部辭典 https://dict.revised.moe.edu.tw/ 。來源再利用及完整性須先確認，交叉校勘尚未自動實作。

## 安全啟動
草稿 PR 只跑離線古文測試樣本，不匯入遠端古籍或呼叫 AI API。正式排程須先審查並由所有者合併至預設分支，再確認使用授權及 GitHub 計費，手動設定 Actions Variables SOURCE_REUSE_APPROVED=true 與 ENABLE_EDITION_PIPELINE=true。未設不匯入。每日 UTC 01:23（臺灣 09:23）匯入一個未處理的序錄或篇章，進度存在 edition-progress 分支，不強制推送、不合併其他分支。Artifacts 有保存期限。關閉 ENABLE_EDITION_PIPELINE 可停止匯入。

## 校訂
state/translations/<段落ID>.json 需包含 source_text_sha256（取自佇列）、translation、notes、reviewed（預設 false）、reviewer。只在實際審閱後標記 reviewed=true；欄位完整性不代表學術正確。ICU 單字注音尚未覆核，尤其多音、通假與古音。未填寫今譯、註釋一律列待辦。本版不包含自動語言模型、完整校勘、分冊合併或自動停用排程；final_edition 固定 false。不可把機器注音當作定稿。無付費 API 呼叫。

本機：安裝 requirements.txt、ICU uconv、Noto CJK 字型及 Playwright Chromium，執行 python -m unittest discover -s tests，python build.py --fixture --state /tmp/zhuang-fixture --out out，python render.py out。
