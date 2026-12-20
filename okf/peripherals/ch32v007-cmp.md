---
type: Concept
title: CH32V007 の CMP（電圧コンパレータ）
description: CMP1/CMP2 の入力・出力経路、TIM1 ブレーク接続、レジスタ。検証 4.1〜4.3 の設計根拠。
tags: [cmp, ch32v007, tim1]
devices: [CH32V007]
sources: [ch32v007-datasheet, ch32v00x-reference-manual-v1-6]
evidence: document
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-20 }
---

# 構成

- CMP1 は汎用。P入力は PC5/PB3/PD2、N入力は PC2/PD5/PA6 から選ぶ。[^rm][^ds]
- CMP2 は P 入力が OPA1 の出力に内部接続され、N 入力は内部基準 VCMP2_REF（`OPA_CTLR1` の VBCMPSEL で選択、VBEN=1 のときのみ有効）。外部ピンだけでは刺激できない。[^rm]
- 出力は `OPA_CTLR2.MODE1` で選ぶ。00: PC0 に出力、01: TIM1_CH4 へ内部接続、10: TIM2_CH4 へ内部接続。[^rm]
- ヒステリシスは `HYEN1`（±24 mV）、デジタルフィルタは `FILT_EN`/`FILT_SEL`（0.33/0.5 µs）。[^rm]

# TIM1 ブレーク

`OPA_CTLR2.BKIN_CFG`（bit 27:26）で TIM1 のブレーク源を選ぶ。00: IO、01: CMP1、10: CMP2、11: OPA。[^rm] データシートは CMP1 の OUT3 を TIM1 BKIN、CMP2 の OUT0 を TIM1 BKIN と記し、OUT1/OUT2 を TIM1/TIM2 の CH4、CMP1 OUT4 と CMP2 OUT1 を「出力 High でシステムリセット」とする。[^ds] レジスタ記述と OUT 番号の対応は資料間で表現が異なるため、実機で確認する。

# 検証への含意（資料から読み取れる範囲）

- **CMP の出力極性反転ビットは、V1.6 の `OPA_CTLR2` に見当たらない。** 検証 4.2 の「出力反転」は、極性設定ではなく入力が基準を跨いだときの出力レベルの遷移として観測する前提に置き直す必要がある。要確認。
- `CMP_LOCK`（bit 31）のリセット値は 1。設定前に `CMP_KEY`（0x40024014）へ KEY1=0x45670123、KEY2=0xCDEF89AB を順に書いて解除する想定。サンプルで実測するまで仮説とする。[^rm]
- `OPA_CTLR2` は 0x4002400C、`OPA_CTLR1` は 0x40024004。[^rm]
- CMP1→TIM1 BKIN の試験は、PC0 ではなく内部経路（MODE1 とは独立に BKIN_CFG=01）で足りる。入力は PC5/PB3/PD2 と PC2/PD5/PA6 から Pico が駆動できる組を選ぶ。

# CH32V007K8U6（QFN32）の端子

PB3 = 1、PA6 = 3、PC0 = 13、PC2 = 15、PC5 = 19、PD2 = 24、PD5 = 27 番ピン。[^ds2] 基板のヘッダ対応は実物で未確認。

[^rm]: ch32v00x-reference-manual-v1-6、PDF p.236（17.2.3）、p.241-242（17.3.4）。
[^ds]: ch32v007-datasheet、PDF p.16（1.4.18）。
[^ds2]: ch32v007-datasheet、Table 2-1、PDF p.22 以降。
