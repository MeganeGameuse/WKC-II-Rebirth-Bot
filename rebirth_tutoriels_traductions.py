"""Traductions éditoriales complètes des tutoriels 01 et 02."""
TRANSLATIONS = {
(1,'US'): ('⚜️ ROYAL ARCHIVES — TUTORIAL 01', r'''Welcome, adventurer! This Windows guide will help you prepare to join the White Knight Chronicles II — Rebirth community.

**Requirements**
A compatible PC, up-to-date graphics drivers and disk space for the emulator and games. Check the requirements in the RPCS3 guide.

**1️⃣ Download RPCS3**
• [Official download](https://rpcs3.net/download)
• Choose the Windows build suitable for your PC.
• Extract the entire archive with [7-Zip](https://www.7-zip.org/) to a dedicated folder such as `C:\RPCS3`.
• If needed, install the [Microsoft Visual C++ x64 redistributable](https://aka.ms/vs/17/release/VC_redist.x64.exe).
• Run `rpcs3.exe` from the extracted folder.

**2️⃣ Download PS3 firmware**
• Open the [official PlayStation page](https://www.playstation.com/fr-fr/support/hardware/ps3/system-software/).
• Under the computer update instructions, download the latest official version. If necessary, right-click the download link and choose Save As.
• The expected file is `PS3UPDAT.PUP`. Do not extract it.

**3️⃣ Install firmware in RPCS3**
• In RPCS3, select **File → Install Firmware**.
• Select `PS3UPDAT.PUP` and confirm if prompted.
• Wait until installation and module compilation finish. Do not close RPCS3 during this process.

**4️⃣ Verify the installation**
• Check that installation completes without errors.
• RPCS3 is now ready for the game installation step, subject to game compatibility.
• PS3 firmware and the game's Japanese 1.15 update are separate things.

**🛠️ Need help?**
Reply to this topic with your operating system, CPU, GPU, RAM, RPCS3 version and a screenshot of the error (without personal information).

📖 [RPCS3 quickstart](https://rpcs3.net/quickstart)
⚠️ Use official downloads and a legally obtained copy of the game.'''),
(1,'JP'): ('⚜️ 王立文書館 — チュートリアル 01', r'''冒険者の皆さん、ようこそ！このWindows向けガイドでは、White Knight Chronicles II — Rebirthコミュニティに参加するための準備を説明します。

**必要なもの**
対応するPC、最新のグラフィックスドライバー、エミュレーターとゲーム用の空き容量が必要です。動作要件はRPCS3のガイドで確認してください。

**1️⃣ RPCS3をダウンロード**
• [公式ダウンロード](https://rpcs3.net/download)
• PCに合ったWindows版を選択します。
• [7-Zip](https://www.7-zip.org/)でアーカイブ全体を専用フォルダー（例：`C:\RPCS3`）に展開します。
• 必要に応じて[Microsoft Visual C++ x64 再頒布可能パッケージ](https://aka.ms/vs/17/release/VC_redist.x64.exe)をインストールします。
• 展開先から`rpcs3.exe`を起動します。

**2️⃣ PS3ファームウェアをダウンロード**
• [PlayStation公式ページ](https://www.playstation.com/fr-fr/support/hardware/ps3/system-software/)を開きます。
• PCを使ったアップデートの項目から最新の公式版をダウンロードします。必要に応じてリンクを右クリックし、名前を付けて保存してください。
• ファイル名は`PS3UPDAT.PUP`です。展開しないでください。

**3️⃣ RPCS3にファームウェアをインストール**
• RPCS3で **File → Install Firmware** を選択します。
• `PS3UPDAT.PUP`を選択し、必要に応じて確認します。
• インストールとモジュールのコンパイルが完了するまで待ちます。処理中はRPCS3を閉じないでください。

**4️⃣ インストールを確認**
• エラーなく完了したことを確認します。
• 対応ゲームであれば、次のゲームのインストール手順に進めます。
• PS3のファームウェアとゲームの日本版アップデート1.15は別のものです。

**🛠️ 困ったときは**
OS、CPU、GPU、RAM、RPCS3のバージョン、エラー画面の画像をこのトピックに投稿してください（個人情報は含めないでください）。

📖 [RPCS3スタートガイド](https://rpcs3.net/quickstart)
⚠️ 公式配布ファイルと合法的に入手したゲームを使用してください。'''),
(2,'US'): ('⚜️ ROYAL ARCHIVES — TUTORIAL 02', r'''Welcome, adventurer! After TUTORIAL 01, install the North American edition of White Knight Chronicles II in RPCS3 to join Rebirth.

**1️⃣ Choose the correct edition**
• 🇺🇸 **`BLUS30784`: North American edition to install for now.**
• 🇯🇵 `BCJS30042`: Japanese technical reference for future Rebirth work (translation and 1.15 content). Do not install it instead of BLUS for this tutorial.
• 🇪🇺 `BCES01085`: European edition, not selected for this installation.
The Japanese development reference and the edition currently required for players are different. Wait for official Rebirth instructions before migrating.

**2️⃣ Prepare your personal copy**
Use a legally obtained copy of your own disc in a format supported by RPCS3. The [RPCS3 guide](https://rpcs3.net/quickstart) explains how to prepare games. No game download links are provided.
Keep your original copy unchanged and put working files on an SSD if possible, e.g. `D:\JeuxPS3`.

**3️⃣ Add the game to RPCS3**
📁 **Folder format:** the game folder must contain `PS3_GAME` (with `PARAM.SFO` and `USRDIR`) and normally `PS3_DISC.SFB`. In RPCS3, use **File → Add Games**, select the game folder or its parent, then check that it appears in the list.
💿 **ISO format:** recent RPCS3 builds support compatible decrypted ISOs. Use **File → Add ISO Games** (the wording may vary), then select the image or folder as requested. If the option is missing, check your RPCS3 version or use a compatible folder-format copy.
Do not put a disc copy in `dev_hdd0/game` or simply rename an ISO as a folder.

**4️⃣ Verify the edition**
In the game list, find the title, serial number and Version column. Make sure the serial number is `BLUS30784`. Otherwise, stop and check your edition. Do not mix files from different regions.

**5️⃣ First launch**
Double-click the game. Let RPCS3 compile modules and shaders, and allow any game data installation to finish. Check that the menu appears. Back up existing saves before changing anything. Do not delete your data to resolve an error.

**🛠️ Troubleshooting**
Game missing: check the folder structure or image format and refresh the list. Black screen or error: post the serial number, RPCS3 version, hardware and error message here (without personal information).

**➡️ Next: follow Rebirth instructions for BLUS30784**
Do not install the Japanese 1.15 update on BLUS30784 or use a patch from another region. Compatible updates, GeoNet, RPCN and settings will be covered separately.

📖 [Quickstart](https://rpcs3.net/quickstart) • [Compatibility](https://rpcs3.net/compatibility) • [RPCS3 releases](https://github.com/RPCS3/rpcs3/releases)'''),
(2,'JP'): ('⚜️ 王立文書館 — チュートリアル 02', r'''冒険者の皆さん、ようこそ！チュートリアル01の次は、Rebirthに参加するためにWhite Knight Chronicles IIの北米版をRPCS3にインストールします。

**1️⃣ 正しいエディションを選択**
• 🇺🇸 **`BLUS30784`：現時点でインストールする北米版です。**
• 🇯🇵 `BCJS30042`：今後のRebirth開発（翻訳と1.15のコンテンツ）の技術的な基準となる日本版です。このガイドではBLUSの代わりにインストールしないでください。
• 🇪🇺 `BCES01085`：欧州版です。今回のインストール対象ではありません。
開発の基準となる日本版と、現時点でプレイヤーに推奨する版は異なります。移行する前にRebirthの正式な案内をお待ちください。

**2️⃣ 自分のゲームを準備**
合法的に入手した自分のディスクのコピーを、RPCS3が対応する形式で使用してください。[RPCS3ガイド](https://rpcs3.net/quickstart)にゲームの準備方法が記載されています。ゲームのダウンロードリンクは提供しません。
元のコピーは変更せず、可能であれば作業用ファイルをSSD（例：`D:\JeuxPS3`）に置いてください。

**3️⃣ RPCS3にゲームを追加**
📁 **フォルダー形式：** ゲームフォルダーには`PS3_GAME`（内部に`PARAM.SFO`と`USRDIR`）と通常`PS3_DISC.SFB`が必要です。RPCS3で **File → Add Games** を選択し、ゲームフォルダーまたはその親フォルダーを指定して一覧に表示されることを確認します。
💿 **ISO形式：** 最近のRPCS3では対応する復号済みISOを利用できます。**File → Add ISO Games**（名称が異なる場合があります）を選択し、画面の指示に従いイメージまたはフォルダーを指定します。項目がない場合はRPCS3のバージョンを確認するか、対応するフォルダー形式のコピーを使用してください。
ディスクのコピーを`dev_hdd0/game`に置いたり、ISOを単にフォルダー名へ変更したりしないでください。

**4️⃣ エディションを確認**
ゲーム一覧でタイトル、シリアル番号、Version欄を確認します。シリアル番号が必ず`BLUS30784`であることを確認してください。異なる場合は作業を中止してエディションを確認します。異なる地域版のファイルを混在させないでください。

**5️⃣ 初回起動**
ゲームをダブルクリックします。モジュールとシェーダーのコンパイル、および必要なゲームデータのインストールが完了するまで待ちます。メニューが表示されることを確認します。既存のセーブデータは変更前にバックアップし、エラー解消のために削除しないでください。

**🛠️ トラブルが発生した場合**
ゲームが表示されない場合はフォルダー構成やイメージ形式を確認して一覧を更新してください。黒画面やエラーの場合は、シリアル番号、RPCS3のバージョン、PC構成、エラーメッセージをこのトピックに投稿してください（個人情報は含めないでください）。

**➡️ 次の手順：BLUS30784向けRebirthの案内に従う**
BLUS30784に日本版アップデート1.15や別地域版のパッチを適用しないでください。対応アップデート、GeoNet、RPCN、設定は別のガイドで説明します。

📖 [スタートガイド](https://rpcs3.net/quickstart) • [互換性一覧](https://rpcs3.net/compatibility) • [RPCS3リリース](https://github.com/RPCS3/rpcs3/releases)''')}
