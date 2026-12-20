"""Per-device constants for HIL (single source of truth for device-specific values)."""
from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = "ch32v003"
# Sample frameworks: samples live in samples_<device>_<framework>/. ch32fun is the default.
FRAMEWORKS = ("ch32fun", "arduino", "wch")
DEFAULT_FRAMEWORK = "ch32fun"

# TSSOP20 physical pin numbers. CH32V003F4P6: CH32V003 datasheet pin table.
# CH32V002F4P6: CH32V002 datasheet V1.7 pinout (PDF p.13) and table 2-1 (PDF p.16-19);
# identical to CH32V003F4P6 (VSS=7 and VDD=9 are power, not listed).
_TSSOP20 = {"PD4": 1, "PD5": 2, "PD6": 3, "PD7": 4, "PA1": 5, "PA2": 6, "PD0": 8,
            "PC0": 10, "PC1": 11, "PC2": 12, "PC3": 13, "PC4": 14, "PC5": 15,
            "PC6": 16, "PC7": 17, "PD1": 18, "PD2": 19, "PD3": 20}

# CH32V004F6U1 QFN20, datasheet V1.7 table 2-1 (VSS=4, VDD=6).
_V004_QFN20 = {"PD7": 1, "PA1": 2, "PA2": 3, "PD0": 5, "PC0": 7,
               "PC1": 8, "PC2": 9, "PC3": 10, "PC4": 11, "PC5": 12,
               "PC6": 13, "PC7": 14, "PD1": 15, "PD2": 16, "PD3": 17,
               "PD4": 18, "PD5": 19, "PD6": 20}

# CH32V005D6U6 QFN12, datasheet V2.0 table 2-2 (VSS=exposed pad, VDD=4). PD7/PA4 share pin 12.
_V005_QFN12 = {"PA1": 1, "PA2": 2, "PD0": 3, "PC0": 5, "PC3": 6, "PC4": 7,
               "PC6": 8, "PC7": 9, "PD1": 10, "PD4": 11, "PD7": 12}

# CH32V007K8U6 QFN32, datasheet V1.8 table 2-1 (VSS = exposed pad 0, VDD = 17).
_V007_QFN32 = {"PB3": 1, "PA5": 2, "PA6": 3, "PA7": 4, "PA0": 5, "PA1": 6, "PA2": 7, "PD0": 8, "PA3": 9,
               "PB0": 10, "PB1": 11, "PB2": 12, "PC0": 13, "PC1": 14, "PC2": 15, "PC3": 16, "PC4": 18,
               "PC5": 19, "PC6": 20, "PC7": 21, "PB4": 22, "PD1": 23, "PD2": 24, "PD3": 25, "PD4": 26,
               "PD5": 27, "PD6": 28, "PB5": 29, "PB6": 30, "PD7": 31, "PA4": 32}

# ch32fun application sources shared by CH32V002, CH32V004, CH32V005, CH32V006 and CH32V007 (formerly
# samples_ch32v002_ch32fun/). Other devices need their own build and hardware evidence.
FUN_SHARED_ROOT = "samples_ch32v00x_ch32fun"

# Matrix states for which a HIL test of the sample is skipped on that device.
SKIP_STATES = {"excluded", "not-ported"}


class DeviceError(ValueError):
    pass


@dataclass(frozen=True)
class Device:
    name: str            # CLI / sample-directory name, e.g. "ch32v002"
    part: str            # HIL config dut.device, e.g. "CH32V002F4P6"
    target_mcu: str      # ch32fun TARGET_MCU and result metadata `target`
    chip: str            # fixed minichlink "Detected <chip>"
    chip_id_type: int | None  # expected upper 12 bits of 0x1ffff704, checked before flash
    physical: dict
    default_config: str
    matrix: str
    framework: str = DEFAULT_FRAMEWORK
    # Explicit ch32fun source root (repo-relative), decoupled from the device name so that devices can share
    # application sources. A shared root is built once per target into build/<name>/ (see samples_*/target.mk).
    # None keeps the legacy layout samples_<name>_<framework>/ with the artifact directly in the sample directory.
    fun_root: str | None = None
    # Samples that disable SDI on purpose (they need PD1 as a peripheral output). A device with any such sample is power-cycled
    # before every programmer stage (see Dut.power_cycle), because the previous test may have left SDI off.
    sdi_off_samples: tuple = ()

    @property
    def sample_root(self) -> Path:
        if self.framework == DEFAULT_FRAMEWORK and self.fun_root:
            return ROOT / self.fun_root
        return ROOT / f"samples_{self.name}_{self.framework}"

    @property
    def per_target_build(self) -> bool:
        """True when artifacts live in <sample>/build/<name>/ (shared ch32fun sources)."""
        return self.framework == DEFAULT_FRAMEWORK and self.fun_root is not None

    def artifact(self, sample_dir: Path, name: str = "main.bin") -> Path:
        return sample_dir / "build" / self.name / name if self.per_target_build else sample_dir / name

    def sample_dir(self, sample: str) -> Path:
        return self.sample_root / sample

    def matrix_entries(self) -> list:
        path = ROOT / self.matrix
        return json.loads(path.read_text())["entries"] if path.is_file() else []

    def skip_reason(self, sample: str) -> str | None:
        """Why a HIL test of `sample` cannot run on this device, or None."""
        for entry in self.matrix_entries():
            if entry.get("sample") == sample and entry.get("state") in SKIP_STATES:
                return f"{self.name}: {sample} is {entry['state']} in {self.matrix}: {entry.get('note', '')}"
        if not (self.sample_dir(sample) / "Makefile").is_file():
            return f"{self.name}: sample {self.sample_dir(sample).relative_to(ROOT)} does not exist"
        return None


DEVICES = {
    "ch32v003": Device("ch32v003", "CH32V003F4P6", "CH32V003", "CH32V003", None, _TSSOP20,
                       "hil/configs/gpio_blink.json", "hil/matrix.json"),
    "ch32v002": Device("ch32v002", "CH32V002F4P6", "CH32V002", "CH32V002", 0x002, _TSSOP20,
                       "hil/configs/ch32v002_gpio_blink.json", "hil/matrix_ch32v002.json",
                       fun_root=FUN_SHARED_ROOT),
    "ch32v004": Device("ch32v004", "CH32V004F6U1", "CH32V004", "CH32V004", 0x004, _V004_QFN20,
                       "hil/configs/ch32v004_gpio_blink.json", "hil/matrix_ch32v004.json",
                       fun_root=FUN_SHARED_ROOT),
    "ch32v005": Device("ch32v005", "CH32V005D6U6", "CH32V005", "CH32V005", 0x005, _V005_QFN12,
                       "hil/configs/ch32v005_gpio_blink.json", "hil/matrix_ch32v005.json",
                       fun_root=FUN_SHARED_ROOT, sdi_off_samples=("i2c_master", "ssd1306_i2c")),
    "ch32v007": Device("ch32v007", "CH32V007K8U6", "CH32V007", "CH32V007", 0x007, _V007_QFN32,
                       "hil/configs/ch32v007_gpio_blink.json", "hil/matrix_ch32v007.json",
                       fun_root=FUN_SHARED_ROOT),
    # Physical pins follow the CH32V006F8P7 TSSOP20 definition (identical to F4P6); F8P6 itself is unverified.
    "ch32v006": Device("ch32v006", "CH32V006F8P6", "CH32V006", "CH32V006", 0x006, _TSSOP20,
                       "hil/configs/ch32v006_gpio_blink.json", "hil/matrix_ch32v006.json",
                       fun_root=FUN_SHARED_ROOT),
}
BY_PART = {d.part: d for d in DEVICES.values()}
# Verification matrix per (device, non-default framework); the ch32fun matrix is Device.matrix.
FRAMEWORK_MATRICES = {
    ("ch32v003", "arduino"): "hil/matrix_arduino.json",
    ("ch32v002", "arduino"): "hil/matrix_ch32v002_arduino.json",
    ("ch32v004", "arduino"): "hil/matrix_ch32v004_arduino.json",
    ("ch32v003", "wch"): "hil/matrix_wch.json",
    ("ch32v002", "wch"): "hil/matrix_ch32v002_wch.json",
    ("ch32v004", "wch"): "hil/matrix_ch32v004_wch.json",
    ("ch32v006", "arduino"): "hil/matrix_ch32v006_arduino.json",
    ("ch32v006", "wch"): "hil/matrix_ch32v006_wch.json",
}  # A (device, framework) pair missing here is rejected by get() before any hardware access.


def check_framework(framework: str) -> str:
    if framework not in FRAMEWORKS:
        raise DeviceError(f"unknown HIL framework {framework!r}; use one of {list(FRAMEWORKS)}")
    return framework


def get(name: str, framework: str = DEFAULT_FRAMEWORK) -> Device:
    """Device for `name`; with a non-default framework, its sample root and matrix follow that framework."""
    try:
        device = DEVICES[name]
    except (KeyError, TypeError):
        raise DeviceError(f"unknown HIL device {name!r}; use one of {sorted(DEVICES)}") from None
    if check_framework(framework) == DEFAULT_FRAMEWORK:
        return device
    if (name, framework) not in FRAMEWORK_MATRICES:
        raise DeviceError(f"framework {framework!r} is not available for HIL device {name!r}")
    return dataclasses.replace(device, framework=framework, matrix=FRAMEWORK_MATRICES[(name, framework)])
