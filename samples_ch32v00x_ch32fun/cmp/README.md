# cmp（標準 ch32fun、CH32V007 専用）

CMP1 の P 入力 PD2 と N 入力 PD5 を比べ、結果（PD2 が PD5 より高いと 1）を PC0 に出す。ヒステリシス（HYEN1、±24 mV）は有効にする（無効だとゆっくり変わる RC の入力で基準付近の PC0 がチャタリングし、Pico のエッジ取り込み 4096 ワードがあふれた。2026-12-20 の観測）。フィルタと TIM1 ブレークは使わない。`CMP_KEY` に KEY1 → KEY2 を順に書いてロックを解除し、`OPA_CTLR2`（0x4002400C）を書く。ログは出さない。

```sh
make -C samples_ch32v00x_ch32fun/cmp build PREFIX=riscv64-unknown-elf TARGET_MCU=CH32V007
```

根拠: CH32V00X Reference Manual V1.6 の 17.2.3、17.3.4（OPA_CTLR2）、17.3.6（CMP_KEY）、CH32V007/M007 データシート V1.8 の表 2-1。WCH の例は使っていない。観測状態は `hil/matrix_ch32v007.json` を参照する。
