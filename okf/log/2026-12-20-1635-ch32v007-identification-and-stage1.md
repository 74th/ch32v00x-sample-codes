# CH32V007K8U6 の識別と第1段階の HIL

記録日時 2026-12-20 16:4x JST（各試験は 16:34〜16:40 頃に実行。正確な個別時刻は記録していない）。

## 条件
- 対象: CH32V007K8U6（QFN32）。ユーザー申告で、PC0 と SWIO のみ先に接続、のちに第1段階の 6 本（GP8/9/12/13/14/15）と第2段階の配線も接続。PA1・PA2 の 1 µF は最初抜けていたため、ユーザー申告で追加（追加前後の時刻は未記録）。ボード型式・ヘッダ対応は未確認。
- 固定した minichlink 97580959、WCH-LinkE v2.22。配線案: hardware/ch32v007-reproduction.md。

## 結果（実測）
- 識別（16:11 JST）: `Detected CH32V007`、Flash 62 kB、識別値 0x00720620（上位 12 ビットが 0x007）。
- blink_and_read 3 件、uart、adc、pwm、watchdog（IWDG）、sleep_wake、wwdg（3 モード）は **すべて passed**。

## 失敗と経緯
- PC0 のみ接続の時点で test_button_input が失敗（PA1 未接続のため。実測で切り分けたものではない）。
- 全配線後の最初の全体実行（16:23〜16:31）は、Pico が CAPS に無応答 → 「Write timeout」→ USB デバイス消失で全件失敗。その時点で lsusb に Pico も WCH-LinkE も出なかった。ユーザーが PC を再起動して復旧。原因は未特定（短絡の目視確認はユーザーに依頼したが結果は未確認）。
- 再起動後に再実行して上記の合格を得た。

## 未確認
- USART2、TIM3、OPA、TKEY、I2C、SPI、WS2812、SSD1306、CMP は未実施。
- PC5（RST 兼用）を SCK にしたときの再起動有無は未確認。
