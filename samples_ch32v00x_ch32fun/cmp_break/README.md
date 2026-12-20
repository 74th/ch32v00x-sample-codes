# cmp_break（標準 ch32fun、CH32V007 専用）

CMP1（P=PD2、N=PD5、ヒステリシス有効、出力は PC0 にも出る）の出力を TIM1 のブレーク源にする（`OPA_CTLR2.BKIN_CFG`=01）。TIM1 CH4 は PC4 に 1 kHz・デューティ 25 % の PWM を出す。ブレークは `BKP`=1（CMP1 が High で作動）、`OSSI`=1 と `OIS4`=1 で停止レベルは High、`AOE`=1 で CMP1 が Low に戻ると次の更新イベントで復帰する。

```sh
make -C samples_ch32v00x_ch32fun/cmp_break build PREFIX=riscv64-unknown-elf TARGET_MCU=CH32V007
```

根拠: CH32V00X Reference Manual V1.6 の 17.2.3、17.3.4、17.3.6 と TIM1 の BDTR・CTLR2。WCH の例は使っていない。入力の与え方は cmp サンプルと同じ。観測状態は `hil/matrix_ch32v007.json` を参照する。
