/* CMP1 sample, plain ch32fun register access (CH32V007 only). Based on the CH32V00x Reference Manual V1.6 section 17 (CMP) and the
 * CH32V007/M007 datasheet V1.8 table 2-1; not derived from a WCH example. CMP1 compares PD2 (positive, PSEL1=10) with PD5 (negative,
 * NSEL1=01) and drives the result to PC0 (MODE1=00; 1 when PD2 is above PD5). The hysteresis (HYEN1, +-24 mV) is on: without it the slowly rising RC input made PC0 chatter around the reference (observed 2026-12-20,
 * the 4096-word edge capture overflowed). The filter and the TIM1 break source are off.
 * The CMP registers are locked after reset (OPA_CTLR2.CMP_LOCK=1): CMP_KEY gets KEY1 then KEY2 before OPA_CTLR2 is written.
 * No log is printed (PD5 is an analog input here). */
#include "ch32fun.h"
#include <stdint.h>

#define OPA_CTLR2 (*(volatile uint32_t *)0x4002400C)
#define CMP_KEY (*(volatile uint32_t *)0x40024014)
#define CMP_EN1 (1u << 0)
#define CMP_MODE1_PC0 (0u << 1)
#define CMP_HYEN1 (1u << 7)
#define CMP_NSEL1_PD5 (1u << 3)
#define CMP_PSEL1_PD2 (2u << 5)

int main()
{
	SystemInit();
	RCC->APB2PCENR |= RCC_APB2Periph_GPIOC | RCC_APB2Periph_GPIOD | RCC_APB2Periph_AFIO;

	GPIOD->CFGLR &= ~((0xf << (4 * 2)) | (0xf << (4 * 5))); /* PD2, PD5: analog input (CNF=00, MODE=00) */
	GPIOC->CFGLR &= ~(0xf << (4 * 0));
	GPIOC->CFGLR |= (GPIO_Speed_10MHz | GPIO_CNF_OUT_PP_AF) << (4 * 0); /* PC0: CMP1 output */

	CMP_KEY = 0x45670123;
	CMP_KEY = 0xCDEF89AB;
	OPA_CTLR2 = CMP_PSEL1_PD2 | CMP_NSEL1_PD5 | CMP_MODE1_PC0 | CMP_HYEN1 | CMP_EN1;

	while (1)
		;
}
