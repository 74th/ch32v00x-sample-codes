# CH32V005D6U6 の初期配線（資料から起こした案）

QFN12 の端子番号は WCH CH32V006/005 データシート V2.0 の表 2-2（PDF p.25 以降、D6U6 列）、リマップは CH32V00X リファレンスマニュアル V1.6 の表 7-10〜7-13（PDF p.77 付近）に基づく。**実機未接続。ボード型式・ヘッダ対応・オンボード部品・導通は未確認**。番号は MCU 端子で、開発ボードのヘッダ番号ではない。

D6U6 の端子: 1=PA1、2=PA2、3=PD0、4=VDD、5=PC0、6=PC3、7=PC4、8=PC6、9=PC7、10=PD1(SWIO)、11=PD4、12=PD7/PA4(RST)、0=VSS（露出パッド）。PA4 と PD7 は内部で短絡され、両方を出力にしてはならない。

## 第1段階の配線（GPIO・ADC・PWM。リマップなし）

| Pico | 直列抵抗 | MCU（端子） | 用途 |
|---|---:|---|---|
| GND | — | GND | 共通 GND（電源ピンはつながない） |
| GP5 | 1 kΩ | PC0 (5) | 点滅観測 `BLINK` |
| GP12 | 10 kΩ | PA1 (1) | ADC_IN1 / 低速ボタン刺激 |
| GP13 | 10 kΩ | PA2 (2) | ADC_IN0 |
| GP14 | 1 kΩ | PC3 (6) | PWM（TIM1_CH3。V004 の PD2/CH1 の代替） |
| GP15 | 1 kΩ | PC4 (7) | PWM（TIM1_CH4） |

HIL 設定との照合用（`ch32hil/wiring.py` が読む形式）:

| ネット | DUT QFN12 | Pico | 部品 |
|---|---|---|---|
| `BLINK` | PC0 (5) | GP5 (7) | 1 kΩ |
| `ADC_A1_BUTTON` | PA1 (1) | GP12 (16) | 10 kΩ、1 µF から GND |
| `ADC_A0` | PA2 (2) | GP13 (17) | 10 kΩ、1 µF から GND |
| `UART_TX` | PD0 (3) | GP9 (12) | 1 kΩ（UART モード。DUT TX → Pico） |
| `UART_RX` | PD1 (10) | GP8 (11) | 1 kΩ（UART モード。PD1 は SWIO と共用。Pico → DUT RX） |
| `I2C_SDA` | PD0 (3) | GP10 (14) | 220 Ω、DUT VDD へ 4.7 kΩ pull-up（I2C モード。UART モードの `UART_TX` と同じ端子） |
| `I2C_SCL` | PD1 (10) | GP11 (15) | 220 Ω、DUT VDD へ 4.7 kΩ pull-up（I2C モード。PD1 は SWIO と共用） |
| `SPI_MOSI` | PC6 (8) | GP7 (10) | 1 kΩ（MOSI のみ。WS2812 helper 用。SCK・MISO は D6U6 にないため SPI 一式は不可） |
| `PWM_CH1` | PC3 (6) | GP14 (19) | 1 kΩ |
| `PWM_CH4` | PC4 (7) | GP15 (20) | 1 kΩ |

追加部品: PA1 と PA2 を、それぞれ 1 µF を介して GND へ。LinkE は 3.3 V→VDD、GND→GND、SWIO→PD1 (10)。

## 通信系の見込み（資料のみ。第1段階では配線しない）

| 機能 | D6U6 での可否（リマップ表より） |
|---|---|
| SPI（MOSI+MISO+SCK） | 不可の見込み。SCK は PD4(RM=100)/PA1(RM=101) だが、対応する MISO は PD5/PB5 で D6U6 にない。RM=101 なら SCK=PA1、MOSI=PA2 の送信のみ |
| UART（TX+RX） | 往復は PD0(TX)/PD1(RX)（USART1_RM=0010）のみ。PD1 は SWIO と共用。TX のみは PC0（RM=0011）など |
| I2C | PD0(SDA)/PD1(SCL)（I2C_RM=001）のみ。PD1 は SWIO と共用 |
| USART2 | TX=PC4/RX=PD1（USART2_RM=101）のみ。PD1 共用。TX のみは PA2（RM=010） |

PD1 を機能に転用すると SWIO で再書き込みできなくなるおそれがある。安全な再書き込み手順（電源断、RST=PD7 の利用など）を決めるまで配線しない。決定は後続のタスク（3.1・3.2）で行う。
