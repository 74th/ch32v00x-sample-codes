/* CH32V002 port of the CH32V003 sample; details: okf/peripherals/ch32v002-port-differences.md
 *
 * Differences from the CH32V003 version: none in code (BRR = HCLK/baud is the same formula; HCLK is 48 MHz
 * on both). Differences that exist: only the GPIO MODE note below, and the 24 MHz HSI is set in funconfig.h.
 * - GPIO MODE is 1 bit on CH32V00x (V003: 2 bits). GPIO_Speed_10MHz (=1) sets it and works as output;
 *   GPIO_Speed_2MHz (=2) would only set a reserved bit and leave the pin an input. Use 10MHz.
 *
 * Standard-ch32fun test sample (no extralibs). Related book-code intent: uart-register (CC0-1.0).
 * Contract: USART1 115200 8N1 on PD5(TX)/PD6(RX), no remap. CH32V005D6U6 (QFN12) has no PD5/PD6: it uses
 * USART1_RM=0010 = PD0(TX)/PD1(RX) (RM V1.6 Table 7-10). PD1 is shared with SWIO; SWCFG is left at its reset value so SDI stays enabled. Sends "HELLO\n" once at start, then echoes. */
#include "ch32fun.h"

static void put(uint8_t c)
{
    while (!(USART1->STATR & USART_FLAG_TXE)) {}
    USART1->DATAR = c;
}

int main(void)
{
    SystemInit();
#if defined(CH32V005)
    enum { TX_PIN = 0, RX_PIN = 1 };
    RCC->APB2PCENR |= RCC_APB2Periph_GPIOD | RCC_APB2Periph_USART1 | RCC_APB2Periph_AFIO;
    AFIO->PCFR1 = (AFIO->PCFR1 & ~AFIO_PCFR1_USART1_RM) | AFIO_PCFR1_USART1_RM_1; /* 0010: TX=PD0 RX=PD1 */
#else
    enum { TX_PIN = 5, RX_PIN = 6 };
    RCC->APB2PCENR |= RCC_APB2Periph_GPIOD | RCC_APB2Periph_USART1;
#endif
    GPIOD->CFGLR &= ~((0xf << (4 * TX_PIN)) | (0xf << (4 * RX_PIN)));
    GPIOD->CFGLR |= ((GPIO_Speed_10MHz | GPIO_CNF_OUT_PP_AF) << (4 * TX_PIN)) | ((GPIO_Speed_In | GPIO_CNF_IN_FLOATING) << (4 * RX_PIN));
    USART1->CTLR1 = USART_WordLength_8b | USART_Parity_No | USART_Mode_Tx | USART_Mode_Rx;
    USART1->CTLR2 = USART_StopBits_1;
    USART1->CTLR3 = USART_HardwareFlowControl_None;
    USART1->BRR = (FUNCONF_SYSTEM_CORE_CLOCK + 115200 / 2) / 115200;
    USART1->CTLR1 |= CTLR1_UE_Set;
    for (const char *s = "HELLO\n"; *s; ++s) put(*s);
    while (1) {
        if (USART1->STATR & USART_FLAG_RXNE) put(USART1->DATAR);
    }
}
