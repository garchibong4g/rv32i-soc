// accel.h - memory-mapped NN accelerator (AXI slave at 0x2000_0000)
#ifndef ACCEL_H
#define ACCEL_H
#include <stdint.h>
#include "accel_csr.h"
#define ACCEL_BASE 0x20000000u
#define REG(off)   (*(volatile uint32_t*)(ACCEL_BASE + (off)))
#define A_WEIGHT   ACCEL_CSR_WEIGHT_OFFSET
#define A_ACT      ACCEL_CSR_ACT_OFFSET
#define A_CTRL     ACCEL_CSR_CTRL_OFFSET
#define A_STATUS   ACCEL_CSR_STATUS_OFFSET
#define A_RES0     ACCEL_CSR_RESULT0_OFFSET
#define CTRL_START    ACCEL_CSR_CTRL_START_MASK
#define CTRL_RSTCNT   ACCEL_CSR_CTRL_RSTCNT_MASK
#define STATUS_DONE   ACCEL_CSR_STATUS_DONE_MASK
#define RESULT_MBOX (*(volatile uint32_t*)0x10000FFC)  // pass/fail mailbox
#endif
