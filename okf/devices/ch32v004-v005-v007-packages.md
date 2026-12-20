---
type: Concept
title: CH32V004 / CH32V005 / CH32V007 の型番とパッケージ
description: 検証対象 3 型番（F6U1、D6U6、K8U6）の資料上の仕様。
tags: [device, package]
devices: [CH32V004, CH32V005, CH32V007]
sources: [ch32v004-datasheet, ch32v006-datasheet, ch32v007-datasheet]
evidence: document
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-20 }
---

| 型番 | Flash/RAM | GPIO | パッケージ | 備考 |
| --- | --- | --- | --- | --- |
| CH32V004F6U1 | 32 KB / 6 KB | 18 | QFN20L 3×3 mm | ADC 8+2、I2C 1、SPI 1。TSSOP20 品は F6P1。[^v004] |
| CH32V005D6U6 | 32 KB / 6 KB | 11 | QFN12 | ADC 4+2、SPI なし。TouchKey と TIM3 なし。[^v005] |
| CH32V007K8U6 | 62 KB / 8 KB | 31 | QFN32 4×4 mm | 85 ℃。OPA、CMP 2 組、USART 3。[^v007] |

- CH32V005D6U6 の端子は PC0、PA1、PA2、PD0、PD1 などに限られ、PC1/PC2/PD5/PD6/PD2 はない。PD1 は SWIO とリマップの SCL を共用する。[^v005]
- CH32V004 のピン定義は PC0 が QFN20L の 7 番、PD1(SWIO) が 15 番。[^v004] 試験に使った配線は [配線表](/hardware/ch32v004-reproduction.md) を参照（ユーザー申告で、導通は未確認）。
- 「ボードの型式」「実配線」は本ページの範囲外。資料確認のみ。

[^v004]: ch32v004-datasheet、PDF p.2、p.15。
- CH32V007K8U6（QFN32）の端子（データシート V1.8 表 2-1）: PB3=1、PA5=2、PA6=3、PA7=4、PA0=5、PA1=6、PA2=7、PD0=8、PA3=9、PB0=10、PB1=11、PB2=12、PC0=13、PC1=14、PC2=15、PC3=16、VDD=17、PC4=18、PC5=19（RST 兼用）、PC6=20、PC7=21、PB4=22、PD1=23（SWIO）、PD2=24、PD3=25、PD4=26、PD5=27、PD6=28、PB5=29、PB6=30、PD7=31、PA4=32、VSS=露出パッド。実機で SPI の SCK を PC5 に出す試験が通ったことは [ログ](/okf/log/2026-12-20-1635-ch32v007-identification-and-stage1.md) に記録した。

[^v005]: ch32v006-datasheet、PDF p.2、p.4、p.17、p.27。
[^v007]: ch32v007-datasheet、型番表、Table 2-1。
