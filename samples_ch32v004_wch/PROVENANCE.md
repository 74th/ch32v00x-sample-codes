# CH32V004 用 WCH SDK の出所

`sdk/` はリポジトリの `samples_ch32v002_wch/sdk/` を基準として複製した。上流は WCH の https://github.com/openwch/ch32v002_004_005_006_007 、revision `a835ede9ff3e2dca2c6aa652809b85c9775475d2`。元ファイル・ライセンス・SHA-256 は [CH32V002 用の出所記録](../samples_ch32v002_wch/PROVENANCE.md) を参照。元の著作権表示と利用条件を保持する。

CH32V004 向けの変更は `sdk/Ld/Link.ld` のメモリ配置を Flash 32 KiB・RAM 6 KiB とした点、`wch.mk` のデバイスマクロを `CH32V004` とした点。ビルド時に `externals/` の参照用 SDK には依存しない。アプリケーションは CH32V002 サンプルを基準とし、実機結果は CH32V004 のマトリクスに記録する。
