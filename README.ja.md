# agent-skills

Claude Code と Codex 向けに自作した Agent Skills を管理するリポジトリ。

[English](README.md) | 日本語

## 前提条件

スキルを配備して使うには、次のものが必要である。

- Claude Code または Codex
- スキルのインストールに使う [apm](https://github.com/microsoft/apm)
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

apm の lockfile は各スキルをコミット単位で固定する。
そのため、`main` に merge した変更がクライアントに届くのは、agent-skills のパッケージに限定して `apm update -g --yes` を実行し、更新された lockfile をコミットした後である。

## 制約

スキルの編集には次の制約がある。

- 配備先のコピーは直接編集しないこと。
  編集すると、apm の lockfile に記録されたハッシュと内容が食い違う。

## 開発

`tests/` があるスキルを変更したときは、次のコマンドでテストと lint を実行する。

```bash
python3 -m unittest discover -s skills/<name>/tests
uvx ruff check skills/<name>/scripts skills/<name>/tests
```

## ライセンス

このリポジトリは [MIT](LICENSE) で公開する。
同梱した上流のファイルには、それぞれのライセンスが適用される。

- `skills/using-ctx7/references/context7-cli/`：MIT。取得元は [upstash/context7]( https://github.com/upstash/context7 )
- `skills/writing-japanese-tech-docs/references/upstream.md` と `skills/writing-with-cognitive-rhythm/references/upstream.md`：Unlicense。取得元は k16shikano による公開 gist
