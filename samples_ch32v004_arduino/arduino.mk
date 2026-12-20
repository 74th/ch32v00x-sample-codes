# CH32V004F6U1 uses the 1.0.7 CH32VM00X variant with the device's own memory map.
PROFILE ?= ch32v004
# Arduino CLI's sketch profile resolves its platform under data/internal/<profile-hash>.
LD_SOURCE_DIR := $(abspath ../.arduino/official/data/internal/profile/system/CH32VM00X/SRC/Ld)
LD_SCRIPT := $(abspath ../samples_ch32v004_arduino/Link.ld)
LD_RELATIVE := $(shell realpath -m --relative-to=$(LD_SOURCE_DIR) $(LD_SCRIPT))
ARDUINO_FLAGS ?=
override ARDUINO_FLAGS := --build-property upload.maximum_size=32768 --build-property upload.maximum_data_size=6144 --build-property build.ldscript=$(LD_RELATIVE) $(ARDUINO_FLAGS)
include $(dir $(lastword $(MAKEFILE_LIST)))../samples_ch32v003_arduino/arduino.mk
