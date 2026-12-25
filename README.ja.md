# agent-skills

Claude Code と Codex 向けに自作した Agent Skills と共有のエージェントルールを管理するリポジトリ。

[English](README.md) | 日本語

## 前提条件

スキルとルールを配備して使うには、次のものが必要である。

- Claude Code または Codex
- スキルとルールのインストールに使う [apm](https://github.com/microsoft/apm)
- スキルによっては、実行時にほかの CLI が必要。
  詳細は各スキルの `SKILL.md` を参照のこと。

## デプロイ

apm は `skills/` 配下の各スキルのディレクトリを依存としてインストールする。
apm のマニフェストにスキルごとのエントリを追加し、インストールする。

```yaml
dependencies:
  apm:
    - git: mskt4440/agent-skills
      path: skills/<name>
      ref: main
```

```bash
apm install -g
```

共有のエージェントルールは `rules/` 配下の 2 つの apm パッケージで構成する。
`rules/common` は両方のクライアントに適用するルールを、`rules/codex` は Codex がそれらのルールを読み替えるためのガイドを収める。
apm のマニフェストに両方を追加し、`rules/codex` の配備先は Codex だけに限定する。

```yaml
dependencies:
  apm:
    - git: mskt4440/agent-skills
      path: rules/common
      ref: main
    - git: mskt4440/agent-skills
      path: rules/codex
      ref: main
      targets: [codex]
```

`apm install -g` は各ルールを `~/.claude/rules/` に配置する。
続けて `apm compile -g` を実行すると、Codex 向けのガイドと、`applyTo` を持たないすべてのルールが `~/.codex/AGENTS.md` に書き出される。
ガイドが Claude に届かないのは、`~/.claude/CLAUDE.md` を手で書いている場合に限る。
手で書いた `~/.claude/CLAUDE.md` がなければ、`apm compile -g` はガイドをこのファイルにも書き出す。

apm の lockfile は各スキルとルールのパッケージをコミット単位で固定する。
そのため、`main` に merge した変更がクライアントに届くのは、agent-skills のパッケージに限定して `apm update -g --yes` を実行し、更新された lockfile をコミットした後である。
ルールの変更が Codex に届くのは、さらに `apm compile -g` を再実行した後である。

## 制約

スキルとルールの編集には次の制約がある。

- 配備先のコピーは直接編集しないこと。
  編集すると、apm の lockfile に記録されたハッシュと内容が食い違う。
- `applyTo` を持たないルールは Claude だけでなく必ず Codex にも届く。
  依存ごとの `targets:` で絞り込めるのは `apm install` だけで `apm compile -g` は絞り込めないため、このルールを `~/.codex/AGENTS.md` から外すことはできない。
  Claude Code だけに適用するルールも、その旨を本文に明記すれば `rules/common` に置いてよい。
  Codex はそのルールを読み込むが、内容には従わない。

## 開発

`tests/` があるスキルを変更したときは、次のコマンドでテストと lint を実行する。

```bash
python3 -m unittest discover -s skills/<name>/tests
uvx ruff check skills/<name>/scripts skills/<name>/tests
```

ルールを追加または変更するときは、`rules/common/.apm/instructions/<name>.instructions.md` を編集する。
front matter には 1 行の `description:` を書き、一致するファイルだけに適用するルールでは、カンマ区切りの glob を `applyTo:` にも書く。
`applyTo` を持つルールは `paths:` として Claude にだけ届く。

## ライセンス

このリポジトリは [MIT](LICENSE) で公開する。
同梱した上流のファイルには、それぞれのライセンスが適用される。

- `skills/using-ctx7/references/context7-cli/`：MIT。取得元は [upstash/context7]( https://github.com/upstash/context7 )
- `skills/writing-japanese-tech-docs/references/upstream.md` と `skills/writing-with-cognitive-rhythm/references/upstream.md`：Unlicense。取得元は k16shikano による公開 gist
