# CH32V004F6U1 の HIL 配線と検証

CH32V004F6U1 QFN20 の端子番号は WCH CH32V004 データシートの図と表 2-1 に基づく（初版の記述は V1.7。2026-12-20 に V1.9 の表 2-1 と全項目を照合し一致、[OKF の出典](../okf/sources/ch32v004-datasheet.md)）。番号は MCU 端子で、開発ボードのヘッダ番号ではない。基板型式、ヘッダ対応、オンボード部品は未確認。配線はユーザー申告で、VDD–GND は 3.305 V とユーザーが測定した。電圧・波形の校正は未実施。

DUT は WCH-LinkE 3.3 V、Pico は USB から給電し、Pico と DUT の電源ピンをつながずに GND を共通にする。PD1 (15) は LinkE の SWIO、VDD は 6、VSS は 4。電源切替時の信号の切り離しなどは [安全手順](wiring.md) を参照する。

| ネット | DUT QFN20（物理） | Pico（物理） | 部品 |
|---|---|---|---|
| `BLINK` | PC0 (7) | GP5 (7) | 1 kΩ |
| `I2C_SDA` | PC1 (8) | GP10 (14) | 220 Ω、DUT VDD へ 4.7 kΩ pull-up |
| `I2C_SCL` | PC2 (9) | GP11 (15) | 220 Ω、DUT VDD へ 4.7 kΩ pull-up |
| `SPI_SCK` | PC5 (12) | GP6 (9) | 1 kΩ |
| `SPI_MOSI` | PC6 (13) | GP7 (10) | 1 kΩ |
| `SPI_MISO` | PC7 (14) | GP4 (6) | 1 kΩ |
| `UART_TX` | PD5 (19) | GP9 (12) | 1 kΩ |
| `UART_RX` | PD6 (20) | GP8 (11) | 1 kΩ |
| `PWM_CH1` | PD2 (16) | GP14 (19) | 1 kΩ |
| `PWM_CH4` | PC4 (11) | GP15 (20) | 1 kΩ |
| `ADC_A1_BUTTON` | PA1 (2) | GP12 (16) | 10 kΩ、1 µF から GND |
| `ADC_A0` | PA2 (3) | GP13 (17) | 10 kΩ、1 µF から GND |

## データシート V1.9 との照合（資料確認のみ）

上表の全 12 ネットと VDD(6)・VSS(4)・SWIO(PD1=15) の QFN20L 端子番号が、V1.9 表 2-1（PDF p.15 以降）と一致した。使用機能はすべて既定機能で、リマップは不要: PC1=I2C_SDA、PC2=I2C_SCL、PC5=SPI_SCK、PC6=SPI_MOSI、PC7=SPI_MISO、PD5=USART1_TX、PD6=USART1_RX、PD2=TIM1_CH1、PC4=TIM1_CH4（ADC_IN2、MCO も兼ねる）、PA1=ADC_IN1、PA2=ADC_IN0。PC0 は TIM2_CH3 で、点滅は GPIO 出力。基板ヘッダとの対応と導通は引き続き未確認。

固定 submodule の `./scripts/ch32fun.sh build ch32v004`、`./scripts/ch32fun.sh flash ch32v004` を使う。書き込み前に検出名と識別領域の上位型番 0x004 を確認し、書き込み後に全量 readback を照合する。

Pico protocol v2 での試験例は `uv run pytest --hil --hil-device ch32v004 tests/hil/test_blink_and_read.py`。結果と個別の未確認事項は [マトリクス](../hil/matrix_ch32v004.json) と [実験ログ](../okf/log/2026-12-20-1056-ch32v004-identification.md) を参照する。
