/* CH32V002 port of the CH32V003 sample; details: okf/peripherals/ch32v002-port-differences.md
 *
 * Differences from the CH32V003 version: none in registers (CTLR2.FREQ accepts 8-48 MHz, so 48 is valid;
 * CKCFGR 240 fits CCR). No AFIO write: PC1/PC2 are the default I2C1 pins (AFIO_PCFR1 layout differs from V003).
 * - GPIO MODE is 1 bit on CH32V00x (V003: 2 bits). GPIO_Speed_10MHz (=1) sets it and works as output;
 *   GPIO_Speed_2MHz (=2) would only set a reserved bit and leave the pin an input. Use 10MHz.
 *
 * Standard-ch32fun test sample (no extralibs). Related book-code intent: i2c_master-register (CC0-1.0).
 * Contract: I2C1 master 100 kHz on PC2(SCL)/PC1(SDA), external pull-ups required. CH32V005D6U6 (QFN12) has no PC1/PC2:
 * it uses I2C_RM=001 = PD0(SDA)/PD1(SCL) (RM V1.6 Table 7-13-1); PD1 is shared with SWIO, SWCFG stays at its reset value.
 * Every 500 ms: write {0x55,0xAA} to address 0x42, then read 2 bytes. PC0 is high only if the read was {0x12,0x34}. */
#include "ch32fun.h"

static int wait(uint32_t flag)
{
    for (uint32_t n = 0; n < 100000; ++n)
        if (I2C1->STAR1 & flag) return 0;
    return -1;
}

static int xfer(void)
{
    uint8_t bytes[2] = {0, 0};
    int success = 0;
    I2C1->CTLR1 |= I2C_CTLR1_START;
    if (wait(I2C_STAR1_SB)) goto stop;
    I2C1->DATAR = 0x42 << 1;
    if (wait(I2C_STAR1_ADDR)) goto stop;
    (void)I2C1->STAR2;
    for (uint8_t i = 0; i < 2; ++i) {
        if (wait(I2C_STAR1_TXE)) goto stop;
        I2C1->DATAR = i ? 0xAA : 0x55;
    }
    if (wait(I2C_STAR1_BTF)) goto stop;
    I2C1->CTLR1 |= I2C_CTLR1_START;
    if (wait(I2C_STAR1_SB)) goto stop;
    I2C1->CTLR1 |= I2C_CTLR1_ACK;
    I2C1->DATAR = (0x42 << 1) | 1;
    if (wait(I2C_STAR1_ADDR)) goto stop;
    (void)I2C1->STAR2;
    for (uint8_t i = 0; i < 2; ++i) {
        if (i == 1) I2C1->CTLR1 &= ~I2C_CTLR1_ACK;
        if (wait(I2C_STAR1_RXNE)) goto stop;
        bytes[i] = I2C1->DATAR;
    }
    success = bytes[0] == 0x12 && bytes[1] == 0x34;
stop:
    I2C1->CTLR1 |= I2C_CTLR1_STOP;
    I2C1->STAR1 &= ~I2C_STAR1_AF;
    return success;
}

int main(void)
{
    SystemInit();
    RCC->APB2PCENR |= RCC_APB2Periph_GPIOC;
    RCC->APB1PCENR |= RCC_APB1Periph_I2C1;
#if defined(CH32V005)
    RCC->APB2PCENR |= RCC_APB2Periph_GPIOD | RCC_APB2Periph_AFIO;
    AFIO->PCFR1 = (AFIO->PCFR1 & ~AFIO_PCFR1_I2C1_RM) | AFIO_PCFR1_I2C1_RM_0; /* 001: SDA=PD0 SCL=PD1 */
    GPIOD->CFGLR &= ~((0xf << (4 * 0)) | (0xf << (4 * 1)));
    GPIOD->CFGLR |= ((GPIO_Speed_10MHz | GPIO_CNF_OUT_OD_AF) << (4 * 0)) | ((GPIO_Speed_10MHz | GPIO_CNF_OUT_OD_AF) << (4 * 1));
#else
    GPIOC->CFGLR &= ~((0xf << (4 * 1)) | (0xf << (4 * 2)));
    GPIOC->CFGLR |= ((GPIO_Speed_10MHz | GPIO_CNF_OUT_OD_AF) << (4 * 1)) | ((GPIO_Speed_10MHz | GPIO_CNF_OUT_OD_AF) << (4 * 2));
#endif
    I2C1->CTLR2 = FUNCONF_SYSTEM_CORE_CLOCK / 1000000;
    I2C1->CKCFGR = FUNCONF_SYSTEM_CORE_CLOCK / (2 * 100000);
    I2C1->CTLR1 = I2C_CTLR1_PE;
    funPinMode(PC0, GPIO_Speed_10MHz | GPIO_CNF_OUT_PP);
    funDigitalWrite(PC0, FUN_LOW);
#if defined(CH32V005)
    /* PD1 (SCL) is also the SDI/SWIO pad. While SDI is enabled (SWCFG=0, the reset state) the I2C master came up with
     * BUSY set and never produced START (observed 2026-12-20); with SWCFG=100 BUSY stays clear. So after a window in which
     * the programmer can still connect, SDI is turned off and the peripheral is restarted. Only a power cycle restores SDI:
     * flash with `minichlink -t` first, then a normal connection (see ch32hil/dut.py power_cycle). */
#ifndef V005_SDI_WINDOW_MS
#define V005_SDI_WINDOW_MS 2000
#endif
    Delay_Ms(V005_SDI_WINDOW_MS);
    AFIO->PCFR1 |= AFIO_PCFR1_SWCFG_2; /* SWCFG=100: PD1 becomes a normal pin */
    I2C1->CTLR1 = I2C_CTLR1_SWRST;
    I2C1->CTLR1 = 0;
    I2C1->CTLR2 = FUNCONF_SYSTEM_CORE_CLOCK / 1000000;
    I2C1->CKCFGR = FUNCONF_SYSTEM_CORE_CLOCK / (2 * 100000);
    I2C1->CTLR1 = I2C_CTLR1_PE;
#endif
    while (1) {
        funDigitalWrite(PC0, xfer() ? FUN_HIGH : FUN_LOW);
        Delay_Ms(500);
    }
}
