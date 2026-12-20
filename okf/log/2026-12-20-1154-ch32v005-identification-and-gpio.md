# CH32V005D6U6 の識別・書き込み・GPIO 観測

作業日時は 2026-12-20 11:52〜11:54 JST（各 `date` 出力。コマンドごとの時刻は未記録）。記録も同日。DUT はユーザー申告の CH32V005D6U6 開発ボード。配線は [配線案](../../hardware/ch32v005-reproduction.md) の第1段階で、ユーザーが「繋いだ」と申告した。VDD 電圧、導通、基板型式、ヘッダ対応は未測定・未確認。固定 submodule b28d285（minichlink 97580959）、LinkE 2.22、Pico protocol v2。git HEAD は e5cc51e、作業ツリーは変更あり。

## 識別（実測）

`lsusb` で 1a86:8010（WCH-Link）と 2e8a:000a（Pico）を検出。`minichlink -r + 0x1ffff704 4 -b` は `Detected CH32V005`、Flash 32 kB、Part Type 00-53-06-20、Read protection: disabled、`1ffff704: 20 06 53 00`（0x00530620、上位 12 ビット 0x005）。`Something went wrong and we couldn't detect memory region` も表示（V004 と同様、後続の読取は成功）。

## ホスト側の追加

`ch32v005` を `scripts/ch32fun.sh`、`samples_ch32v00x_ch32fun/target.mk`、`ch32hil/devices.py`、`ch32hil/wiring.py`、`hil/configs/ch32v005_gpio_blink.json`、`hil/matrix_ch32v005.json` に追加。`uv run python -m ch32hil.wiring` は一致。マトリクスは blink_and_read 以外すべて not-ported で開始し、他型番の結果は転記していない。

## build・flash・観測（実測）

- `./scripts/ch32fun.sh build ch32v005`: 成功、FLASH 1064 B / 32 KB、RAM 0 B / 6 KB。
- `./scripts/ch32fun.sh flash ch32v005`: 事前検出 CH32V005、識別値確認、書き込み、1064 バイト全量 readback 一致。
- `uv run pytest --hil --hil-device ch32v005 -q -s tests/hil/test_blink_and_read.py --hil-run-dir=xprivate/runs/2026-12-20-ch32v005-gpio`: 3 passed（点滅、意図的不一致と cleanup、PA1 低速刺激）。

## ADC の試行（失敗）

adc を一時的に build-only にして `tests/hil/test_adc.py` を実行。build・flash・readback は成功、`measure` が `ADC_OBSERVE failed: TIMEOUT`。原因は、サンプルが結果を USART1 TX=PD5 に出すが、D6U6 に PD5 がないこと（ソースの記述と、データシート V2.0 表 2-2 に D6U6 の PD5 がないことからの推定。UART 出力の有無の直接観測は未実施）。adc は not-ported に戻した。TX のみなら RM V1.6 表 7-10 の USART1_RM=0010 で PD0 に出せる見込み（資料のみ、サンプル改変と配線追加が必要で未実施）。

## 未確認

VDD 電圧、基板型式、ヘッダ対応、PC0 の High 電圧。PWM(PC3/PC4)、SPI・UART・I2C は未試験。実行後の DUT は blink_and_read を書き込んだ状態。

## 追記: PD1 の転用と再書き込み、watchdog・sleep（2026-12-20 11:59〜12:00 JST）

- **ユーザー指示**: PD1 を使う検証も試す。WCH-LinkE の電源断を伴う書き込みも使えるはず。AFIO 以外のペリフェラルをなるべく試す（「AF 以外」は AFIO 自体を試験対象にしない意味と解釈。要確認）。
- **資料（RM V1.6 `AFIO_PCFR1.SWCFG`）**: リセット後は常に SDI 有効で、SWCFG=100 を書いたときだけ PD1 が GPIO になる。リセット値 0 のままなら、アプリが PD1 を周辺機能に使っても SDI は残る見込み。
- **minichlink の機能（ソース確認、未実行）**: `-t`（3.3 V 停止）、`-3`（3.3 V 再開）、`-u`（電源断による全消去、unbrick）、`-a`（Halt して Reset）。
- **実測**: uart サンプルを V005 用に変更（USART1_RM=0010、TX=PD0、RX=PD1、PD1 は浮動入力、SWCFG は触らない）して書き込み、直後に通常の `minichlink` で識別・再書き込みができた（`FLASH OK, READBACK MATCHED`）。このとき PD1 は LinkE の SWIO にのみ接続し、Pico へは未接続。PD1 を出力に使う場合（I2C SCL の開ドレイン等）と電源断を伴う手順は未試験。
- **watchdog・sleep_wake**: 追加配線なし（PC0 のみ）で `tests/hil/test_watchdog.py` が 2 passed（IWDG 3+6 パルス、sleep の PC0 周期）。マトリクスを hil-verified に更新。
- **uart・adc**: ソースに V005 の分岐を追加し build 成功（FLASH 708 B / 836 B）。Pico への配線が未追加のため実機観測は未実施。

## 追記: UART モード配線での uart・adc・wwdg（2026-12-20 14:18 JST 実行）

ユーザー申告で PD0(3)→1 kΩ→GP9、PD1(10)←1 kΩ←GP8 を追加（PD1 は LinkE の SWIO にも接続したまま）。HIL 設定は `PD1` を既定で SWIO 予約として拒否していたため、`shares_swio: true` を明示した場合だけ許可する形に変更。wwdg サンプルに V005 分岐（TX=PD0）を追加。ホストの単体テストは 416 passed。

`uv run pytest --hil --hil-device ch32v005 -q -s tests/hil/test_uart.py tests/hil/test_adc.py tests/hil/test_wwdg.py` は **5 passed**（uart エコー、adc、wwdg 3 モード）。各試験は build・flash・全量 readback を経ており、PD1 を USART1 RX に使い Pico と LinkE の両方が接続された状態で再書き込みが 3 回以上成功した（実測）。電源断を伴う手順（`-t`/`-3`）と、PD1 を出力に使う場合は未試験。

## 追記: PWM・USART2・OPA（2026-12-20 14:22〜14:40 JST 頃。各 `date` の取得は 14:22 のみ）

- **timer_pwm**: PD2 がないため TIM1 CH3（PC3→GP14）へ分岐。`tests/hil/test_pwm.py` が合格、周期 1002 µs、duty 250499 ppm（判定は 1 kHz・25 % の許容内）。
- **usart2**: TX を PC4（USART2_RM=101）に出し、既存配線の PC4→GP15 で受信。`tests/hil/test_v006_only_ch32fun.py::test_usart2` が合格。USART1 のログは PD0（RM=0010）。
- **opa**: 初回は duty 10 % で PA2 の ADC 読みが 0 になり失敗。`ADC_OBSERVE` を使った切り分けで、OPA を無効にしても同じ（in=0）で、duty 10/50/90 % のとき PA2 読み 0/1530/3167（12 bit）だった。adc サンプルでも duty 10/20/50/80/90 % で 0/76/382/689/791（10 bit 換算）で、**どの duty でも理想の RC レベルより約 0.42 V 低い**。原因は未切り分け（候補: 基板上の部品、PA2 の入力経路、Pico の駆動。他型番での同条件の読みは記録がなく比較できていない）。判定式は変えず、V005 の刺激 duty だけ 20/30 %（利得 8 は 20 %）に変更（`OPA_CASES_BY_DEVICE`）。結果: 利得 4 の out/in 中央値 3.92（duty 20）、3.95（duty 30）、利得 8 は 7.70（duty 20）。高入力は飽和（記録のみ）。
- **tim3・tkey**: V005 に機能がないため excluded。
- 3 本まとめて `uv run pytest --hil --hil-device ch32v005 tests/hil/test_pwm.py tests/hil/test_v006_only_ch32fun.py` は 4 passed、2 skipped（tim3・tkey）。
- 診断用にサンプルを一時的に書き換えて実行したが、元に戻した（`git diff` で意図した V005 分岐のみ）。

## 追記: I2C モードの初回試行（2026-12-20 15:02 JST 実行、失敗）

ユーザー申告で、UART の 2 本を外し、PD0(3)=SDA→GP10（220 Ω）、PD1(10)=SCL→GP11（220 Ω）に差し替えた。4.7 kΩ のプルアップを付けたかどうかは未確認。I2C サンプル（i2c_master・i2c_slave・i2c_slave_helper・ssd1306_i2c）に V005 の分岐（I2C_RM=001）を追加し build は成功（968/792/1488/5472 B）。

`uv run pytest --hil --hil-device ch32v005 --hil-config hil/configs/ch32v005_i2c.json tests/hil/test_i2c.py tests/hil/test_extralibs.py -k "not ws2812"` は 4 failed、1 passed、1 xfailed。失敗は `I2C bus_conflict`（アイドル SDA が Low または arbitration 不一致）と、スレーブの `TIMEOUT`、SSD1306 の frames=0。

切り分け（blink を書いた状態、`GPIO_SAMPLE` 20 点）: GP10(SDA/PD0)=すべて 0、GP11(SCL/PD1)=すべて 1、未接続の GP9・GP8=すべて 0。SDA が Low のままなのでプルアップの欠落または PD0 が Low に引かれている可能性がある。SCL が High なのは、プルアップのほか LinkE の SWIO の駆動でも説明できる。原因は未確定で、ユーザーに配線の確認を依頼する。

## 追記: I2C モード（プルアップ追加後、2026-12-20 15:05〜15:11 JST 実行）

- ユーザー申告で、PD0・PD1 に 4.7 kΩ のプルアップを追加。再測定でアイドルの GP10(SDA)・GP11(SCL) がともに 1（`GPIO_SAMPLE` 20 点）。
- `uv run pytest --hil --hil-device ch32v005 --hil-config hil/configs/ch32v005_i2c.json -rA tests/hil/test_i2c.py tests/hil/test_extralibs.py -k "not ws2812"`: **3 passed、2 failed、1 xfailed**。
  - PASSED: `test_i2c_roles[i2c_slave-_i2c_master]`（DUT スレーブ、Pico マスタ）、`test_extralibs_helper[i2c_slave_helper-…]`、`test_i2c_master_bus_error_observation`（この試験が DUT マスタの動作をどこまで要求するかは未確認）。
  - FAILED: `test_i2c_roles[i2c_master-_i2c_slave]`（`TIMEOUT received=0`）、`test_ssd1306_helper[100khz]`（frames=0）。
  - XFAIL: SSD1306 helper 1 MHz（既存の参考試験）。
- **DUT マスタの失敗の切り分け（実測）**: SDA・SCL の `CAPTURE_START EDGE` で 1.3 s エッジ 0（START が出ていない）。SDI printf（`minichlink -T`）で `I2C1->STAR2=0x0002`（BUSY）が PE 有効化後に立ち、`STAR1=0`（SB が立たない）。PE を切ると BUSY=0。PD0/PD1 の入力レベルは 1（両方 High）。
- **試して効かなかったもの**: 20 ms 待ってから SWRST を繰り返す、GPIOC の PC1/PC2（QFN12 にない端子）をプルアップ入力にする、PD0/PD1 を GPIO で駆動して STOP を作る。いずれも BUSY は 1 のまま。
- **未切り分け**: V004（PC1/PC2）で同じコードが通っていたため、V005 の PD0/PD1 リマップ、SWIO 共用（LinkE 接続）、チップ固有のどれが原因かは分からない。LinkE の SWIO を外した状態での確認は未実施。診断用の変更は元に戻した（コミット済みのソースと一致）。
- 上記の診断ビルド（`-DI2C_DIAG` 相当の printf 追加）はコミットしていない。

## 追記: I2C マスタの原因切り分けと解決（2026-12-20 15:16〜15:47 JST）

- **ユーザー申告・実施**: PD1 を LinkE から外す、LinkE の USB と Pico の USB の抜き挿し（Pico は無応答になったため 2 回）、PD1 の再接続。Pico の無応答は `picotool reboot -f` では復旧せず、ユーザーの抜き挿しで復旧（原因未特定。どちらも Pico でエッジ取得 `CAPTURE_START EDGE` をした後、DUT 側の書き込みや電源操作が続いた後に起きた。前後関係のみで因果は未確認）。
- **SWIO を外した状態の観測**: DUT マスタ（SDI 有効のまま）では SDA が Low に固定、SCL は変化なし（SDA/SCL のエッジ 0）。SWIO の接続は直接の原因ではない。
- **仮説**: リセット後（SWCFG=0）は PD1 のパッドが SDI に占有され、I2C マスタが SCL を引けない（BUSY が立つ）。
- **実験（実測）**: 起動 3 s 後に `AFIO_PCFR1.SWCFG=100` を書き、I2C を SWRST で再初期化した直後の `STAR2.BUSY` を PC0 へ出して Pico（GP5）で観測。PC0 を「BUSY で High」にした版は Low、「BUSY でない時 High」にした反転版は High。**SDI を無効にすると BUSY は 0**（SDI 有効時は PE 有効化後に BUSY=1）。
- **電源断での再接続（実測）**: SDI が無効のファームでは通常接続が `link error`。`minichlink -t`（起動処理を飛ばして 3.3 V を切る）、1 s 待ち、通常接続（3.3 V 再投入を兼ねる）で 0.17 s 後に `Detected CH32V005`、識別値 0x00530620。`-3` は先に SDI 接続を試すので、電源断後の再投入には使えない。
- **実装**: i2c_master・ssd1306_i2c の V005 分岐に「起動 2 s 後に SWCFG=100、周辺を SWRST で再初期化」を追加（2 s は書き込みの接続を受ける窓）。`Dut.power_cycle`（`minichlink -t` と 0.5 s 待ちを flash・readback・reset の前に実行）と `Device.sdi_off_samples` を追加し、該当デバイスの全試験で有効化（直前の試験が SDI を切ったまま終わることがあるため）。ホストのユニットテスト追加（24 passed in test_dut.py）。
- **結果（15:47 JST 実行）**: `uv run pytest --hil --hil-device ch32v005 --hil-config hil/configs/ch32v005_i2c.json -rA tests/hil/test_i2c.py tests/hil/test_extralibs.py -k "not ws2812"` は **5 passed、1 xfailed**（i2c_slave・i2c_master（SCL 98.2 kHz、期待 100 kHz の窓内）・バスエラー観測・i2c_slave_helper・ssd1306_i2c 100 kHz。1 MHz の参考試験は既存どおり XFAIL）。
- **残る制約**: SDI を切ったファームは電源断でしか書き換えられない。起動後 2 s 以内に接続する必要がある。I2C マスタ系ファームの SCL が SDI 無効後にのみ出力できるというのは、BUSY の挙動からの推定で、SDI のパッド占有を直接測ったものではない。

## 追記: ws2812_spi（2026-12-20 15:53 JST 実行）

ユーザー申告で PC6(8)→1 kΩ→GP7(10) を追加。HIL 設定の両方（UART モード・I2C モード）に `SPI_MOSI` を追加。`uv run pytest --hil --hil-device ch32v005 tests/hil/test_extralibs.py -k ws2812` は **1 passed**（SPI1 の MOSI のみ使用、build 1224 B）。ws2812_spi をマトリクスで hil-verified に更新。
