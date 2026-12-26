# Brief template

Fill every section, delete the guidance lines in angle brackets, and pipe the result to `codex-companion.mjs task` on stdin.
Do not save the filled brief to a file.
The body is Japanese because the operator reviews it; keep the four headings unchanged.
For a read-only investigation run, drop the test-writing block from Constraints.

In the personal-agent form with remote execution, the brief may travel as a file instead; the "Remote execution" section of `SKILL.md` covers the transfer and hash check.
In the personal-agent form, add to Done when the report path, and the checkpoint report fields that the "Session continuity" section of `SKILL.md` lists.
In the personal-agent form, also apply the "Brief additions" section of `SKILL.md`: state the implementer role and the ban on re-delegation in Constraints, and for a prose-only change, replace the test-writing block and the test mapping in Done when with the criterion-to-section table.

```markdown
# Goal

<この変更で何を達成するか、なぜ必要かを 1〜2 文で書く。>

# Context

- 背景: <変更が必要な理由。関連する issue やタスクがあればリンクする>
- 従う文書: <対象リポジトリ内のパス (例: docs/PRODUCT.md)、または「なし」。ある場合は「<path> に従うこと。」と書く>
- コードに残す設計判断: <委任後も残す価値がある判断とその理由、または「なし」。ある場合は「理由を該当コードのコメントに書くこと。」と書く>
- 関係するファイル:
  - <path>: <役割と、このタスクで関係する理由>
- 情報が足りないとき: <タスク固有の扱い。例: 「fixture の形式が曖昧なら、どちらかを選ばずに止まって報告すること。」 既定の扱いでよければ「既定」と書く>

# Constraints

- この範囲はオペレーターの承認済み。変更してよいファイルは次のものだけ:
  - <path or glob>
- 触れてはいけないもの: <paths、または「上に挙げた以外のすべて」>
- stage、commit、push をしない。許可したファイル以外を編集しない。
- 範囲外の問題を見つけたら、修正せずに完了報告に書く。
- 実装の規律:
  - 症状ではなく根本原因を直す。
  - 新しい helper を作る前に既存の helper を再利用する。
  - 広い例外捕捉や、失敗を成功に見せかける fallback を入れない。
  - 最小限の実装にする。一度しか使わない抽象化や、仮定の要件のための設計をしない。
- テストは Canon TDD (https://t-wada.hatenablog.jp/entry/canon-tdd-by-kent-beck) に従って書く:
  1. Done when の受け入れ条件からテストリストを作る。
  2. リストから 1 件だけ選んで実行可能なテストにし、失敗することを確認する。
  3. プロダクトコードを変更し、そのテストとそれまでのすべてのテストを通す。途中で気づいたシナリオはリストに追加する。
  4. 必要ならリファクタリングする。テストを通す作業と混ぜない。
  5. リストが空になるまで 2 に戻る。
  - すべてのテストを先に書かない。実装の計算結果を期待値に写さない。アサーションを消したり弱めたりして通さない。
- 同じ方法で何度か試しても進まないとき、またはコマンドや hook に拒否されたときは、止まって試したことを報告する。
<タスク固有の制約があれば追加する。>

# Done when

- 受け入れ条件:
  - AC1: <観察できる振る舞いとして書く。テストコードやテスト名は書かない。複数の読み方ができる振る舞いは「入力 → 期待値」の例で固定する。空入力、0、欠けたキー、エラー経路などの境界もここで閉じる。>
- 検証コマンド (すべて成功すること):
  - `<command>`
- 完了報告に次を含める:
  - 受け入れ条件ごとの対応表: 条件 ID、それを検証するテスト、そのテストが実装前に失敗したときの出力の要点
  - 確認なしに置いた前提のすべて
  - 実行した各チェックについて、何を証明し、何をカバーしないか
```
