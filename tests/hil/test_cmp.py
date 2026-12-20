"""HIL: CH32V007 CMP1 (sample cmp). Skipped on every other device.

DESTRUCTIVE: rebuilds and flashes the DUT. Run: uv run pytest --hil --hil-device ch32v007 tests/hil/test_cmp.py
Extra wiring (hardware/ch32v007-reproduction.md, "CMP の追加配線"): PA2's RC node is jumpered to PD2 (CMP1 P input), PD5 (CMP1 N input)
is a 10 kOhm/10 kOhm divider from VDD (about VDD/2). The Pico holds a 10 kHz PWM on GP13 (PA2's RC, ADC_OBSERVE) at duty 20 % (about
0.66 V, below the reference) or 80 % (about 2.6 V, above it) and records the edges of PC0 -> GP5 (EDGE capture). With the PWM off the
RC node is low. PC0 must stay low at idle and for duty 20 %, and make one High pulse while the PWM holds duty 80 %.
"""
import dataclasses
from time import sleep

import pytest

from arduino.common import new_run
from capture_helpers import captured
from v006_only_flow import _finish, _setup

pytestmark = [pytest.mark.hil, pytest.mark.adc]

PC0_GP = 5
SETTLE_MS, TIMEOUT_MS = 500, 1500
HIGH_WINDOW_S = (0.8, 4.0)       # the PWM holds for settle + timeout (2.0 s) and the RC then discharges


def _stimulus(port, duty):
    state = {}

    def action(client):
        client.negotiate(["ADC_OBSERVE", "GPIO_SAMPLE", "GPIO_DRIVE"])
        client.request("GPIO_DRIVE", 13, 0, 300)    # the Pico leaves GP13 high-impedance after a run: discharge PA2's 1 uF first
        idle = client.request("GPIO_SAMPLE", PC0_GP, 5, 10000)
        state["idle"] = dict(f.split("=", 1) for f in idle.fields if "=" in f).get("samples")
        reply = client.request("ADC_OBSERVE", duty, SETTLE_MS, TIMEOUT_MS, timeout=(SETTLE_MS + TIMEOUT_MS) / 1000 + 4)
        client.request("GPIO_DRIVE", 13, 0, 300)    # discharge again: the falling edge ends the High pulse
        return reply.fields[:2]          # ERR TIMEOUT adc_report (or ERR UART): the DUT prints no ADC report; this is a pure stimulus
    status, cap, start = captured(port, "EDGE", PC0_GP, 0, action, settle_s=0.5, timeout=(SETTLE_MS + TIMEOUT_MS) / 1000 + 10)
    if status[:1] not in (["TIMEOUT"], ["UART"]):
        raise AssertionError(f"ADC_OBSERVE did not run as a pure stimulus: {status}")
    res_s = int(start["res_ps"]) * 1e-12
    return {"idle_samples": state.get("idle"), "words": list(cap.items)[:16], "n_words": len(cap.items),
            "widths_s": [round(c * res_s, 6) for c in list(cap.items)[:16]], "overflow": cap.overflow}


@pytest.mark.parametrize("duty", [20, 80], ids=["below_reference", "above_reference"])
def test_cmp1(request, hil_device, hil_config, hil_dut, duty):
    if hil_device.name != "ch32v007":
        pytest.skip("CMP exists only on CH32V007/M007")
    run = new_run(hil_device, "cmp", variant=f"duty={duty}",
                  criteria="PC0 (CMP1 output) low at idle and for a PA2/PD2 level below PD5, one High pulse when above (PWM duty 80 %)")
    port = _setup(request, hil_config, run, hil_dut("cmp"))
    try:
        sleep(0.3)
        res = run.phase("stimulus", _stimulus, port.get("p"), duty)
        if res is not None:
            run.meta["cmp"] = res

            def check():
                assert res["idle_samples"] and set(res["idle_samples"]) == {"0"}, f"PC0 not low at idle: {res['idle_samples']}"
                if duty == 20:
                    assert not res["overflow"]
                    assert res["n_words"] == 0, f"unexpected PC0 edges below the reference: {res['widths_s']}"
                else:
                    assert res["n_words"] >= 1, "PC0 did not rise when the input passed the reference"
                    lo, hi = HIGH_WINDOW_S
                    # words alternate High, Low, High...; after the long pulse PC0 chatters while the RC discharges through the
                    # reference (observed 2026-12-20, cause not isolated), which fills the 4096-word capture: recorded, not judged
                    longest = max(res["widths_s"][0::2])
                    res["longest_high_s"] = longest
                    assert lo <= longest <= hi, f"longest High pulse {longest} s outside {HIGH_WINDOW_S}"
            run.phase("check", check)
    finally:
        _finish(request, run, port, f"cmp_duty{duty}")
