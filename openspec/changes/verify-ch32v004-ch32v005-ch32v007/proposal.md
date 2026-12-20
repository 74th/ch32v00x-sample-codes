# Proposal

## Why

CH32V004F6U1、CH32V005D6U6、CH32V007K8U6 の開発ボードが新たに入手できた。既存の CH32V002・CH32V006 の試験を再利用し、基板に引き出されたピンで再現できる動作と CH32V007 の追加機能を、型番ごとの証跡で確認する。

## What Changes

- CH32V004F6U1 と CH32V005D6U6 は CH32V002 の ch32fun 検証マトリクスを出発点にする。パッケージと基板の配線を照合し、同じ動作を観測できるリマップを選ぶ。CH32V005 の USART2 など、CH32V002 の試験に含まれない機能の適用可否も記録する。
- CH32V007K8U6 は CH32V006 の共通試験と USART2・TIM3・OPA・TKEY を引き継ぐ。追加の検証として、CMP1 の出力が、入力が基準を跨ぐのに応じて遷移する動作（極性を選ぶビットはリファレンスマニュアル V1.6 の CMP にない）と、利用可能な内蔵経路で CMP が TIM1 の PWM を停止させる動作を確認する。
- CH32V004 は Arduino と WCH SDK でも CH32V002 の各マトリクスを基準に移植し、実機観測と制約を追跡する。
- 3 型番向けにターゲット別ビルド、書き込み前の対象識別、全量 readback、Pico HIL を追加する。実機結果と、端子・治具などの制約で観測できなかった範囲をボード別に記録する。

## Capabilities

### New Capabilities

### Modified Capabilities

- `ch32fun-sample-workflow` — 3 型番の検証マトリクス、共通サンプルの適用、CH32V007 の CMP サンプルと観測条件。
- `arduino-sample-workflow` — CH32V004 の Arduino サンプルと実機検証。
- `wch-sdk-sample-workflow` — CH32V004 の WCH SDK サンプルと実機検証。
- `hil-test-runner` — 3 型番の明示選択、書き込み前の照合、ターゲット別成果物と証跡。

## Impact

主な対象は `samples_ch32v00x_ch32fun/`、`scripts/ch32fun.sh`、`ch32hil/`、`hil/`、`tests/`、配線資料、`README.md`、`okf/log/`。CH32V004 は ch32fun・Arduino・WCH SDK を対象とする。CH32V005・007 の Arduino・WCH SDK、実モーターを接続する試験、シリーズ全型番の網羅は後続とする。
