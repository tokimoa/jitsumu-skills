# jitsumu-skills

日本語の業務に使える 6 種類の Agent Skills です。議事録の決定事項、規程の引用、広告の見逃しなど、仕事ごとに確認するポイントをまとめました。

**広告運用の方へ**　[原稿を 1 件試す](docs/examples.md#広告審査) · [判定から模擬入稿まで追う](https://github.com/tokimoa/jitsumu-foundry/blob/main/docs/ad.md)

## まずは期日を検算する

Python 3.10 以上でリポジトリのルートから実行できます。モデルも追加パッケージも使いません。

```sh
python skills/due-guardrail-ja/scripts/resolve_date.py 2026-04-01 "来月末まで"
python skills/due-guardrail-ja/scripts/resolve_date.py --verify 2026-05-20 "来週金曜" 2026-06-05
python skills/due-guardrail-ja/scripts/resolve_date.py 2026-04-01 "3営業日以内"
```

```text
2026-05-31
NG (expected 2026-05-29)
UNRESOLVED
```

最後の例は会社の休日が分からないため保留です。日付の候補を複数含む文章も、先頭の候補に決めつけません。

## どの仕事で使うか

| スキル | 確認すること | 検証状況 |
|---|---|---|
| [議事録](skills/meeting-minutes-ja/SKILL.md) | 提案と最終決定を分け、担当者を補わない | 40 問で比較 |
| [社内規程 QA](skills/kitei-qa-ja/SKILL.md) | 規程にない回答や文書間の矛盾を明示する | 57 問で比較 |
| [広告審査](skills/ad-review-ja/SKILL.md) | 禁止語の修正と専門家への引き継ぎを分ける | 架空の広告 15 件で比較 |
| [期日の検算](skills/due-guardrail-ja/SKILL.md) | 単独の期日表現を日付に換算する | Python で自動テスト |
| [稟議書](skills/ringi-draft-ja/SKILL.md) | 決裁事項と不明な金額を区別する | 記入例あり、未測定 |
| [敬語メール](skills/keigo-mail-ja/SKILL.md) | 目的と相手の次の行動を明確にする | 文例あり、未測定 |

[6 件の入力例と期待する結果](docs/examples.md) · [実測結果と、指示を変えて悪化した例](docs/results.md)

## Codex で使う

[ZIP](https://github.com/tokimoa/jitsumu-skills/archive/refs/heads/main.zip) を展開するか、次のコマンドで取得します。

```sh
git clone https://github.com/tokimoa/jitsumu-skills.git
```

1. 使うスキルのフォルダを丸ごと、作業先のリポジトリの `.agents/skills/` にコピーします。広告審査なら `.agents/skills/ad-review-ja/SKILL.md` がある状態です。既に同名のものがあれば差分を確認してください。
2. Codex でその作業先を開き、[入力例](docs/examples.md) を渡します。新しいスキルが表示されない場合は Codex を再起動します。[公式ガイド](https://developers.openai.com/codex/skills/)
3. 実際の資料に置き換える前に、出力に根拠があるか、未確定の情報を補っていないかを確認します。

単独のモデルで試す場合は SKILL.md の先頭のメタデータを除いた本文と入力例を渡します。参照ファイルやスクリプトは、実行環境が読めるようにしてください。期日スクリプトを実行できなければ検算済みとは扱いません。

## 自分のケースで測る

広告審査では gpt-oss-20b の判定一致が 11/15 から 12/15 に増えても、リスクの見逃しは 1/7 から 2/7 に増えました。自分の業務でも、失敗を 1 件ずつ残して同じ入力で比較してください。

- [jitsumu-foundry](https://github.com/tokimoa/jitsumu-foundry) で失敗例を追加して、指示やルールの変更を比較する。
- [jitsumu-metrics](https://github.com/tokimoa/jitsumu-metrics) で同じ案件を繰り返したときの合格率を測る。

[MIT License](LICENSE) · [開発とテスト](AGENTS.md)

[期日を誤って確定した 2 例](docs/examples.md#期日を誤って確定した-2-例) · [3 プロジェクトの失敗事例集](https://github.com/tokimoa/jitsumu-foundry/blob/main/docs/failures.md)
