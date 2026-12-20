# CH32V007K8U6 の HIL 配線案

QFN32 の端子番号は WCH CH32V007/M007 データシート V1.8 の表 2-1（PDF p.22 以降）に基づく。番号は MCU 端子で、**開発ボードのヘッダ番号ではない**。**実機未接続。ボード型式・ヘッダ対応・オンボード部品・導通・電圧は未確認**。ここに書いた配線は資料から起こした案で、実測ではない。

VDD は 17 番、VSS は底面の露出パッド（0 番）、SWIO は PD1 (23)。電源は WCH-LinkE の 3.3 V、Pico は USB 給電で、Pico と DUT の電源ピンはつながず GND のみ共通にする。安全な切り替え手順は [配線の安全手順](wiring.md) を参照する。

QFN32 には既定のピンで V006（TSSOP20）と同じ機能が揃うため、ネット名・Pico 側・部品は [V006 の配線](wiring-proposal.md) と同じにし、DUT の端子番号だけ QFN32 に置き換えた。

| ネット | DUT QFN32 | Pico | 部品 |
|---|---|---|---|
| `BLINK` | PC0 (13) | GP5 (7) | 1 kΩ（CMP1_OUT0 の観測にも使う） |
| `I2C_SDA` | PC1 (14) | GP10 (14) | 220 Ω、DUT VDD へ 4.7 kΩ pull-up |
| `I2C_SCL` | PC2 (15) | GP11 (15) | 220 Ω、DUT VDD へ 4.7 kΩ pull-up |
| `SPI_SCK` | PC5 (19) | GP6 (9) | 1 kΩ（PC5 は RST 機能を兼ねる。下記） |
| `SPI_MOSI` | PC6 (20) | GP7 (10) | 1 kΩ |
| `SPI_MISO` | PC7 (21) | GP4 (6) | 1 kΩ |
| `UART_TX` | PD5 (27) | GP9 (12) | 1 kΩ |
| `UART_RX` | PD6 (28) | GP8 (11) | 1 kΩ |
| `PWM_CH1` | PD2 (24) | GP14 (19) | 1 kΩ（USART2 の TX 受信にも使う） |
| `PWM_CH4` | PC4 (18) | GP15 (20) | 1 kΩ |
| `ADC_A1_BUTTON` | PA1 (6) | GP12 (16) | 10 kΩ、1 µF から GND |
| `ADC_A0` | PA2 (7) | GP13 (17) | 10 kΩ、1 µF から GND |

## 注意（資料から）

- **PC5 はリセット端子を兼ねる**（表 2-1 の既定機能に `RST`、「PC5 をリセットに使うときは内部プルアップが既定で有効」）。SPI の SCK を PC5 に出す試験でチップが再起動するか、まだ分からない。実機で確認し、再起動するなら SPI のリマップ（RM V1.6 表 7-12 の SPI_RM=110: SCK=PB5、MOSI=PB4、MISO=PC7）または NRST の GPIO 化を検討する。
- PA1/PA2 を水晶に使う設定（`PA1PA2_RM`）を有効にしない。
- CMP（CMP1: P 入力 PC5/PB3/PD2、N 入力 PC2/PD5/PA6、出力 PC0）の配線は、CMP の試験を始める段階で別に決める。

## CMP の追加配線（cmp サンプル用）

CMP1 の入力は PD2（P）と PD5（N）で、通常の配線では PD2 が PWM_CH1、PD5 が UART_TX につながっている。Pico が駆動できる端子は GP12/GP13 などに限られるため、次の 2 点を足す（Pico 側の配線は変えない）。他の試験の前に外す。

| 追加 | 内容 |
|---|---|
| PA2 と PD2 | PA2 の RC 節点（10 kΩ と 1 µF の接続点）と PD2 を 1 本でつなぐ。Pico の GP13（10 kHz PWM、`ADC_OBSERVE`）が P 入力を作る |
| PD5 の分圧 | PD5 から DUT の VDD へ 10 kΩ、PD5 から GND へ 10 kΩ。N 入力は約 VDD/2 の基準 |

出力は PC0（既存の BLINK、GP5）で観測する。PD2 は GP14 へ、PD5 は GP9 へ 1 kΩ でつながったままだが、Pico 側は入力（高インピーダンス）なので影響は小さい見込み（実測していない）。
