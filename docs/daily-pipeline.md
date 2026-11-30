# 每日持續編纂候選 v0.6

本草稿整合已存來源、注音、離線 AI 草稿、錯誤計數、版本保存與分冊 PDF。正式運作需先獨立審查、確認底本電子整理的公開再利用授權、確認計費，並由所有者合併及設定 ENABLE_EDITION_PIPELINE=true、SOURCE_REUSE_APPROVED=true；離線模型另須 ENABLE_OFFLINE_TRANSLATION=true。只使用公開倉庫標準 Ubuntu CPU runner，沒有付費推理 API，不保證 GitHub 帳戶其他服務費用。

每次最多一個來源篇目及四個待譯段落，單段累積三次格式失敗後列入阻塞，先處理未嘗試段落。基礎設施失敗不計為文本錯誤。成果保存至 edition-progress，輸出分冊及合訂初稿；不覆寫原文、不自動覆核、不自動合併。完成全部草稿後不再下載模型；排程仍需所有者關閉。跨底本逐段對齊、異文判決、古注疏分層與人工覆核仍待完成；目前不能宣稱全書學術定稿。Artifact 保存七天，長期版本為 state。
