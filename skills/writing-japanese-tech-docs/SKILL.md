---
name: writing-japanese-tech-docs
description: >-
  Japanese technical prose style guide for documents and proposals.
  Enforces paragraph structure, argument rigor, cognitive load management, and LLM-pattern avoidance.
  Use when writing or editing Japanese technical documents (docs/, proposals, README, design documents, requirements), reviewing Japanese prose quality, or when the user asks to improve Japanese writing.
  Does NOT apply to conversational responses, slide body text, quick notes (summaries, meeting memos, TODOs), or code comments.
  Also applies to any other Japanese text that the user or the environment's instructions designate as in scope.
  Trigger on '日本語チェック', '文章レビュー', '校正', 'prose review', 'writing review', '文体', '冗長', 'LLMっぽい', '技術文書'.
---

# writing-japanese-tech-docs

日本語の技術散文（ドキュメント、proposal、設計文書、requirements 等）の品質規範。
会話応答やスライド本文には適用しない。

## 基本規範

最初に `references/upstream.md` を読み、そのすべてを適用する。
これは公開されている日本語技術文書の文章規範（Unlicense）を、リビジョンを固定して取り込んだものである。
このファイルの以下の節は、その規範への追加と上書きである。
両者が食い違うときは、このファイルを優先する。

取り込んだ規範には書籍原稿を前提にした言い回し（「本書」「章」）がある。
ドキュメントや proposal に適用するときは、文書全体と節に読み替える。

## Scope

| 適用する | 適用しない |
|---|---|
| `docs/` 配下の技術文書 | 会話応答（応答の口調は別の規定が制御） |
| Proposal, README, design documents, requirements | スライド body text |
| ブログ記事下書き | Speaker notes |
| ユーザーの指示や環境のルールで対象に指定された文書 | 速記ノート（要約, MTG メモ, TODO） |
| | コードコメント（英語で書く） |
| | PR/MR description と issue 本文 |

## 整形

- 一文一行。
  改行は文の終わりで入れる
- 箇条書き（`-` / `*` / 番号リスト）の各項目も1項目1行。
  桁数による途中改行をしない
- 段落間は空行 1 行
- コード・ログ・設定値はコードブロックで囲む
- 本題から逸れる補足は脚注にする
- 初出の定義語は太字、以降の言及は「」で囲む
- 全角ダッシュ（——）を本文中で使わない。
  文の切れ目には句点を使う
- 中黒（・）で並列項目を列挙しない。
  箇条書きか読点区切りを使う
- 見出しの直後に見出しを置かない（導入文を挟む）
- 定義リストには全角コロン（：）を使い、項目名と説明を分離する

## 書き換えの点検

- 文単位の修正を重ねた後は、段落全体を通して読み直し、文間の論理接続が破綻していないか確認する
- 書き換えの際、元の文が保証していた内容を落とさない。
  文を短くする過程で条件や制約が消えることがあるため、書き換え前後で保証の集合が同じかを確認する
- 主語と述語が同語反復になっていないか点検する。
  名詞に含まれる動作を再度述語で述べる文は主語がねじれている疑いがある（「判定領域が判定される」「検査項目を検査する」）。
  名詞側か述語側のどちらかを、動作を含まない語に置き換える
- 動詞と目的語のコロケーションが日本語として自然か確認する（例: 「紹介を完了」→「紹介を実施」）

## 借用語と造語

他分野の用語や比喩を、その分野の知識を持たない読者に定義なく持ち込まない。
次の3種が混入しやすい。

- 他分野の術語 — 化学・物理由来の語（律速、平衡、共役）をソフトウェア文脈で使う場合は、平叙な語（ボトルネック、均衡状態）に置き換える
- 競技の比喩 — 将棋・囲碁由来の語（一手、詰み、定石）は業界共通ではない
- 造語 — その場で作った複合語（体感コスト、常時ロード予算）は初出で定義するか、平叙な説明に置き換える

判定は「この語を検索して同じ意味の説明が出てくるか」で行う。
出てこなければ造語か他分野の借用である。

## 帰属

- 他者（カスタマー、同僚、引用元）の発言・見解を記述する際は「〜は〜と述べた」「〜によれば」等で帰属を明示する
- 主語を省略して著者自身の分析と他者の見解を混同させない

## LLM パターンの追加

取り込んだ規範の「LLM っぽい表現の禁止」に、次の語を加える。

- 空虚な形容：「本質的」
- 空虚な動詞：「紐解く」「浮き彫りにする」

## 使い方

### 生成時
新しい日本語技術文書を書くとき、`references/upstream.md` とこのファイルの各節を制約として適用する。

### レビュー時
既存の日本語テキストに対して品質チェックする場合:

1. テキストを段落単位で読む
2. 各規範への違反を検出する
3. 違反を重要度順にグループ化して報告:
   - 論証の誤り（取り込んだ規範の「論証の厳密さ」）
   - 用語と主語述語の問題（このファイルの「借用語と造語」「書き換えの点検」、取り込んだ規範の「視点と語り」「翻訳調の比喩と擬人化の禁止」）
   - 構成の問題（取り込んだ規範の「段落と論証の構成」）
   - LLM パターン（取り込んだ規範の「LLM っぽい表現の禁止」と、このファイルの「LLM パターンの追加」）
   - 冗長（取り込んだ規範の「冗長の排除」）
   - 整形（このファイルの「整形」）
4. 修正案を提示する（原文との差分が分かる形で）

## 取り込んだ規範の更新

`references/upstream.md` はこのリポジトリに同梱しており、リビジョンは更新スクリプト `scripts/update-vendored.sh` で固定している。
ファイルを直接編集しても、次の取得で上書きされる。
規範を変えたいときは、このファイルに追加か上書きとして書く。

## 他スキルとの関係

- requirements.md の内容品質もこの skill でチェックできる（FR の文言が曖昧でないか等）
- `docs/learnings/` 配下の散文もこの skill が管轄（docs/ 配下の技術文書であるため適用対象）
