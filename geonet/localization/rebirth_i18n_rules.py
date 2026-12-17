"""Editorial translations of the exact archived Rebirth rules, not new policy."""
from hashlib import sha256
SOURCE_HASH='36a367ca4588dd38e0b4aab1993fc06bd9c3077c5d0cc0a9e8ef55910f6250e1'
def matches_rules(text):
    return isinstance(text,str) and sha256(text.encode()).hexdigest()==SOURCE_HASH
RULE_TRANSLATIONS = {
'US': '''Welcome to **White Knight Chronicles II — Rebirth**, an independent community dedicated to the game, GeoNet and restoring its content.

**1 — Respect and kindness**
Respect every member, regardless of language, platform or experience. Insults, discrimination, harassment, threats and targeted provocation are prohibited.

**2 — Organized discussions**
Use appropriate channels. Avoid spam, excessive mentions, unauthorized advertising and repetitive messages. Keep discussions accessible and constructive.

**3 — A fair adventure**
In multiplayer, respect other players, their availability and session rules. Do not impose cheating, bug exploitation or disruptive behavior on others. Do not distribute methods intended to harm players or the service.

**4 — Spoilers and assistance**
Clearly mark story and quest spoilers, using Discord spoiler tags when needed. Help beginners without judgment.

**5 — Security and privacy**
Never publish tokens, passwords, personal information or private conversations without consent. Malicious links, scams and impersonation are prohibited. Report incidents to staff by ticket.

**6 — Game, patches and copyright**
Use a legally obtained copy of the game. Do not share unauthorized ISOs, ROMs or protected files. Check trusted resources before installing a patch; back up your data. Do not present Rebirth as an official project of Sony, Level-5 or Yuvi.

**7 — Contributions and testing**
Reports must be factual: platform, version, steps and results. Respect authors, credits and licenses. Do not present experimental content as validated.

**8 — Appropriate community content**
Pornographic, hateful or shocking content and illicit solicitation are prohibited. Follow Discord's Terms of Service and Community Guidelines.

**9 — Moderation and appeals**
Staff may remove content, issue warnings, temporarily restrict or exclude members according to severity and repeated violations. Serious incidents may result in immediate exclusion. To appeal a decision, contact staff privately rather than resolving the dispute publicly.

**10 — Entering Balandor**
By accepting the rules, you agree to follow them. Then use the roles channel to select your preferences by reaction. Staff will announce major rule updates.

⚔️ Enjoy your adventure on GeoNet!''',
'JP': '''**White Knight Chronicles II — Rebirth** へようこそ。本コミュニティはゲーム、GeoNet、およびコンテンツの復元を目的とする独立したコミュニティです。

**1 — 尊重と思いやり**
言語、プラットフォーム、経験にかかわらず、すべてのメンバーを尊重してください。侮辱、差別、嫌がらせ、脅迫、特定の人を狙った挑発は禁止です。

**2 — 整理された交流**
適切なチャンネルを使用してください。スパム、過剰なメンション、無許可の広告、繰り返しの投稿は避け、誰もが参加しやすい建設的な議論を心がけてください。

**3 — 公平な冒険**
マルチプレイでは他のプレイヤー、プレイ可能時間、遠征のルールを尊重してください。他の人に不正行為、バグの悪用、迷惑行為を強制しないでください。プレイヤーやサービスに害を与える方法を広めないでください。

**4 — ネタバレと助け合い**
ストーリーやクエストのネタバレには明示的な注意を付け、必要に応じてDiscordのスポイラー機能を使ってください。初心者には偏見なく協力しましょう。

**5 — セキュリティとプライバシー**
トークン、パスワード、個人情報、非公開の会話を同意なく公開しないでください。悪意のあるリンク、詐欺、なりすましは禁止です。問題はチケットでスタッフに報告してください。

**6 — ゲーム、パッチ、著作権**
合法的に入手したゲームを使用してください。無許可のISO、ROM、保護されたファイルの共有は禁止です。パッチの導入前に信頼できる情報を確認し、データをバックアップしてください。RebirthをSony、Level-5、Yuviの公式プロジェクトとして紹介しないでください。

**7 — 貢献とテスト**
報告は事実に基づき、プラットフォーム、バージョン、手順、結果を記載してください。作者、クレジット、ライセンスを尊重し、実験段階の内容を検証済みと説明しないでください。

**8 — コミュニティに適した内容**
ポルノ、憎悪を助長する内容、衝撃的な内容、違法な勧誘は禁止です。Discordの利用規約とコミュニティガイドラインも守ってください。

**9 — モデレーションと異議申し立て**
違反の重大性や繰り返しに応じて、スタッフは投稿の削除、警告、一時的な制限、追放を行うことがあります。重大な違反では即時追放となる場合があります。異議がある場合は公開の場で争わず、スタッフに個別に連絡してください。

**10 — バランドールへの入場**
ルールに同意することで、ルールを守ることを約束します。その後、ロール選択チャンネルでリアクションにより希望を設定してください。重要なルール変更はスタッフが告知します。

⚔️ GeoNetでの冒険を楽しんでください！'''
}
