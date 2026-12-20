# CH32V004F6U1 WCH SDK サンプル

リポジトリの CH32V002 用 WCH SDK サンプルを基準に、デバイスマクロとメモリ配置を CH32V004 に合わせる。SDK の出所と変更は [PROVENANCE](PROVENANCE.md) を参照。書き込みは固定 ch32fun の minichlink を使う。

`make -C samples_ch32v004_wch/blink_and_read build`

`uv run pytest --hil --hil-device ch32v004 --hil-framework wch tests/hil/wch`

対象と結果は [マトリクス](../hil/matrix_ch32v004_wch.json)、配線と電源条件は [再現手順](../hardware/ch32v004-reproduction.md)、作業の詳細は [ログ](../okf/log/2026-12-20-1120-ch32v004-arduino-wch.md) を参照。
