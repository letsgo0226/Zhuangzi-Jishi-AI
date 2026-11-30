# v0.14 文言注音逐字覆核候選流程
每個字音以篇目、原文列、Unicode 偏移、原字、原文列 SHA-256 定位；不只依漢字做全域替換。可建立本機完整字音清單，並核對外部校訂決定。必須列出校訂者聲明、語境理由及至少兩個不同文獻定位。這些是結構檢查，不能驗證人員身分、來源獨立性或學術正確性，因此仍 reviewed=false，亦不直接覆寫 PDF。
陸德明釋文候選層的「音某」「某某反／切」只提取為歷史音義候選證據，不直接轉為國語，不假定相鄰字就是被注字。
現代字音參考：教育部重編國語辭典 https://dict.revised.moe.edu.tw/ ；教育部公眾授權網 https://language.moe.gov.tw/001/Upload/Files/site_content/M0001/respub/index.html 。辭典資料為 CC BY-ND 3.0 TW；不下載或重發改作辭典資料庫。僅記錄個別參考連結及自行撰寫的判讀。修正數數詞條 ID 為134045。
本機命令：python reading_review.py --record state/sources/01.json --out reading-review.json [--decisions decisions.json]。不公開底本文字、歷史線索或校訂者資料。新分支避免干擾全書 PDF 渲染；尚待測試與整合。