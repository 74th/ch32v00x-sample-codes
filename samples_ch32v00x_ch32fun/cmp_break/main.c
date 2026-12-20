/* CMP1 -> TIM1 break sample, plain ch32fun register access (CH32V007 only). Based on the CH32V00x Reference Manual V1.6 17.2.3 / 17.3.4
 * (OPA_CTLR2.BKIN_CFG = 01: CMP1 is the TIM1 break source). CMP1 as in samples_ch32v00x_ch32fun/cmp (P=PD2, N=PD5, hysteresis on, output also
 * on PC0). TIM1 CH4 on PC4 outputs 1 kHz PWM, 25 % duty. Break: BKE=1, BKP=1 (active high: the CMP1 output going High breaks), OSSI=1 with
 * OIS4=1, so the break forces PC4 High (idle level); AOE=1, so the outputs resume at the next update event once CMP1 is Low again. */
#include "ch32fun.h"
#include <stdint.h>

#define OPA_CTLR2 (*(volatile uint32_t *)0x4002400C)
#define CMP_KEY (*(volatile uint32_t *)0x40024014)
#define CMP_EN1 (1u << 0)
#define CMP_NSEL1_PD5 (1u << 3)
#define CMP_PSEL1_PD2 (2u << 5)
#define CMP_HYEN1 (1u << 7)
#define CMP_BKIN_CFG_CMP1 (1u << 26)

int main()
{
	SystemInit();
	RCC->APB2PCENR |= RCC_APB2Periph_GPIOC | RCC_APB2Periph_GPIOD | RCC_APB2Periph_AFIO | RCC_APB2Periph_TIM1;

	GPIOD->CFGLR &= ~((0xf << (4 * 2)) | (0xf << (4 * 5)));
	GPIOC->CFGLR &= ~((0xf << (4 * 0)) | (0xf << (4 * 4)));
	GPIOC->CFGLR |= ((GPIO_Speed_10MHz | GPIO_CNF_OUT_PP_AF) << (4 * 0)) | ((GPIO_Speed_10MHz | GPIO_CNF_OUT_PP_AF) << (4 * 4));

	CMP_KEY = 0x45670123;
	CMP_KEY = 0xCDEF89AB;
	OPA_CTLR2 = CMP_BKIN_CFG_CMP1 | CMP_PSEL1_PD2 | CMP_NSEL1_PD5 | CMP_HYEN1 | CMP_EN1;

	TIM1->PSC = FUNCONF_SYSTEM_CORE_CLOCK / 1000000 - 1; /* 1 MHz tick */
	TIM1->ATRLR = 999;                                   /* 1 kHz */
	TIM1->CHCTLR2 = TIM1_CHCTLR2_OC4M_2 | TIM1_CHCTLR2_OC4M_1 | TIM1_CHCTLR2_OC4PE;
	TIM1->CH4CVR = 250;
	TIM1->CCER = TIM1_CCER_CC4E;
	TIM1->CTLR2 = TIM1_CTLR2_OIS4;
	TIM1->BDTR = TIM1_BDTR_BKE | TIM1_BDTR_BKP | TIM1_BDTR_AOE | TIM1_BDTR_OSSI | TIM1_BDTR_MOE;
	TIM1->CTLR1 = TIM1_CTLR1_ARPE | TIM1_CTLR1_CEN;
	TIM1->SWEVGR = TIM1_SWEVGR_UG;
	while (1)
		;
}
