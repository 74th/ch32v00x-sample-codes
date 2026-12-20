# CH32V004F6U1 Arduino サンプル

公式 Arduino Core CH32 1.0.7 と Arduino CLI 1.5.1 を profile に固定し、リポジトリの CH32V002 用サンプルを基準とする。UART は CH32V006 用を基準にする。004 専用 board 定義が配布されていないため CH32V006K8 の variant を使い、`Link.ld` とサイズ検査を対象の Flash 32 KiB・RAM 6 KiB に合わせる。書き込みは固定 ch32fun の minichlink を使う。

`make -C samples_ch32v004_arduino/blink_and_read build`

`uv run pytest --hil --hil-device ch32v004 --hil-framework arduino tests/hil/arduino`

対象と結果は [マトリクス](../hil/matrix_ch32v004_arduino.json)、配線と電源条件は [再現手順](../hardware/ch32v004-reproduction.md)、作業の詳細は [ログ](../okf/log/2026-12-20-1120-ch32v004-arduino-wch.md) を参照。
