"""HIL: CH32V007 CMP1 -> TIM1 break (sample cmp_break). Skipped on every other device.

DESTRUCTIVE: rebuilds and flashes the DUT. Run: uv run pytest --hil --hil-device ch32v007 tests/hil/test_cmp_break.py
Wiring as for test_cmp.py (PA2 jumpered to PD2, PD5 a VDD/2 divider). The DUT outputs 1 kHz / 25 % PWM on TIM1 CH4 (PC4 -> GP15). The Pico holds
GP13's PWM at duty 20 % (below the reference: PC4 keeps its PWM) or 80 % (above: the break forces PC4 High) while GP15 is recorded as EDGE
words (High/Low widths); afterwards GP13 is driven Low so CMP1 clears and the PWM must resume.
"""
from time import sleep

import pytest

from arduino.common import new_run
from capture_helpers import captured
from v006_only_flow import _finish, _setup

pytestmark = [pytest.mark.hil, pytest.mark.pwm]

PC4_GP = 15
SETTLE_MS, TIMEOUT_MS = 500, 1500
HOLD_S = (SETTLE_MS + TIMEOUT_MS) / 1000


def _stimulus(port, duty):
    def action(client):
        client.negotiate(["ADC_OBSERVE", "GPIO_DRIVE"])
        client.request("GPIO_DRIVE", 13, 0, 300)    # discharge PA2's 1 uF first
        reply = client.request("ADC_OBSERVE", duty, SETTLE_MS, TIMEOUT_MS, timeout=HOLD_S + 4)
        client.request("GPIO_DRIVE", 13, 0, 300)    # CMP1 clears: the PWM must come back
        client.request("GPIO_DRIVE", 13, 0, 300)
        return reply.fields[:2]
    status, cap, start = captured(port, "EDGE", PC4_GP, 0, action, settle_s=0.3, timeout=HOLD_S + 12)
    if status[:1] not in (["TIMEOUT"], ["UART"]):
        raise AssertionError(f"ADC_OBSERVE did not run as a pure stimulus: {status}")
    res_s = int(start["res_ps"]) * 1e-12
    return [c * res_s for c in cap.items], cap.overflow


def _pwm_like(widths, start):
    """True when a High word near `start` is about 250 us and the following Low about 750 us (1 kHz, 25 %)."""
    for i in range(start, min(len(widths) - 1, start + 40), 2):
        if 200e-6 <= widths[i] <= 300e-6 and 650e-6 <= widths[i + 1] <= 850e-6:
            return True
    return False


@pytest.mark.parametrize("duty", [20, 80], ids=["no_break", "break_and_resume"])
def test_cmp1_tim1_break(request, hil_device, hil_config, hil_dut, duty):
    if hil_device.name != "ch32v007":
        pytest.skip("CMP exists only on CH32V007/M007")
    run = new_run(hil_device, "cmp_break", variant=f"duty={duty}",
                  criteria="TIM1 CH4 PWM (PC4, 1 kHz 25 %) runs below the CMP1 reference; above it the break holds PC4 High; PWM resumes after release")
    port = _setup(request, hil_config, run, hil_dut("cmp_break"))
    try:
        sleep(0.3)
        res = run.phase("stimulus", _stimulus, port.get("p"), duty)
        if res is not None:
            widths, overflow = res
            longest_high = max(widths[0::2]) if widths[0::2] else 0.0
            longest_idx = widths.index(longest_high) if widths else 0
            run.meta["cmp_break"] = {"n_words": len(widths), "overflow": overflow, "longest_high_s": round(longest_high, 6),
                                     "longest_high_index": longest_idx, "first_words_s": [round(w, 6) for w in widths[:6]]}

            def check():
                assert _pwm_like(widths, 0) or _pwm_like(widths, 1), "no 1 kHz / 25 % PWM seen on PC4 at the start"
                if duty == 20:
                    assert longest_high < 0.01, f"PC4 held High for {longest_high} s although the input stayed below the reference"
                else:
                    assert 0.8 <= longest_high <= 4.0, f"break hold {longest_high} s outside 0.8..4.0 s"
                    assert longest_idx % 2 == 0, "the long pulse is a Low (stop level should be High)"
                    assert _pwm_like(widths, longest_idx + 1 + 1), "PWM did not resume after the break was released"
            run.phase("check", check)
    finally:
        _finish(request, run, port, f"cmp_break_duty{duty}")
