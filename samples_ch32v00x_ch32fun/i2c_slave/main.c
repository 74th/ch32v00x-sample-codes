/* CH32V002 port of the CH32V003 sample; details: okf/peripherals/ch32v002-port-differences.md
 *
 * Differences from the CH32V003 version: none in registers (see i2c_master). No AFIO write; PC1/PC2 default pins.
 * - GPIO MODE is 1 bit on CH32V00x (V003: 2 bits). GPIO_Speed_10MHz (=1) sets it and works as output;
 *   GPIO_Speed_2MHz (=2) would only set a reserved bit and leave the pin an input. Use 10MHz.
 *
 * Standard-ch32fun test sample (no extralibs). Related book-code intent: i2c_slave-register (CC0-1.0).
 * Contract: I2C1 slave address 0x42 on PC2(SCL)/PC1(SDA). Master writes are stored (last 2 bytes);
 * master reads return the stored bytes (0x00,0x00 before any write). Polling implementation. */
#include "ch32fun.h"

int main(void)
{
    uint8_t buf[2] = {0, 0}, wi = 0, ri = 0;
    SystemInit();
    RCC->APB2PCENR |= RCC_APB2Periph_GPIOC;
    RCC->APB1PCENR |= RCC_APB1Periph_I2C1;
#if defined(CH32V005)
    /* CH32V005D6U6 has no PC1/PC2: I2C_RM=001 = SDA PD0 / SCL PD1 (PD1 shared with SWIO) */
    RCC->APB2PCENR |= RCC_APB2Periph_GPIOD | RCC_APB2Periph_AFIO;
    AFIO->PCFR1 = (AFIO->PCFR1 & ~AFIO_PCFR1_I2C1_RM) | AFIO_PCFR1_I2C1_RM_0;
    GPIOD->CFGLR &= ~((0xf << (4 * 0)) | (0xf << (4 * 1)));
    GPIOD->CFGLR |= ((GPIO_Speed_10MHz | GPIO_CNF_OUT_OD_AF) << (4 * 0)) | ((GPIO_Speed_10MHz | GPIO_CNF_OUT_OD_AF) << (4 * 1));
#else
    GPIOC->CFGLR &= ~((0xf << (4 * 1)) | (0xf << (4 * 2)));
    GPIOC->CFGLR |= ((GPIO_Speed_10MHz | GPIO_CNF_OUT_OD_AF) << (4 * 1)) | ((GPIO_Speed_10MHz | GPIO_CNF_OUT_OD_AF) << (4 * 2));
#endif
    I2C1->CTLR2 = FUNCONF_SYSTEM_CORE_CLOCK / 1000000;
    I2C1->CKCFGR = FUNCONF_SYSTEM_CORE_CLOCK / (2 * 100000);
    I2C1->OADDR1 = 0x42 << 1;
    I2C1->CTLR1 = I2C_CTLR1_PE | I2C_CTLR1_ACK;
    while (1) {
        uint16_t s1 = I2C1->STAR1;
        if (s1 & I2C_STAR1_ADDR) {
            (void)I2C1->STAR2;
            wi = ri = 0;
        } else if (s1 & I2C_STAR1_RXNE) {
            buf[wi++ & 1] = I2C1->DATAR;
        } else if (s1 & I2C_STAR1_TXE) {
            I2C1->DATAR = buf[ri++ & 1];
        } else if (s1 & I2C_STAR1_STOPF) {
            I2C1->CTLR1 |= I2C_CTLR1_PE; /* clears STOPF */
        } else if (s1 & I2C_STAR1_AF) {
            I2C1->STAR1 &= ~I2C_STAR1_AF;
        }
    }
}
