# Validation results

Validated against upstream commit `fea1441` using Icarus 12.0 and Verilator 5.032.

| Check | Result |
|---|---|
| Existing Icarus tests before changes | 6 of 6 passed |
| Existing Icarus tests after changes | 6 of 6 passed |
| Python tool tests, including narrow CSR RTL simulation | 9 passed |
| Regression manifest | 15 of 15 runs passed |
| Verilator subset | 14 runs passed |
| Firmware SoC test on Icarus | 1 run passed |
| Randomized CSR operations | 5,000 across 5 seeds |
| Generated-file freshness | Both specifications passed |
| Coverage merge, export and annotation | Passed |

Verilator's annotation summary reports 266 of 773 instrumented coverage points covered (tool display 34%). This includes RTL and testbench instrumentation and is partial code coverage. It is not a functional coverage result or a signoff claim. The runner produces the full raw coverage database, LCOV export and annotated files under `build/regression`.

The firmware SoC test fails identically on the unmodified upstream and modified design in Verilator, with mailbox `bad0bad0` at cycle 213. Both pass in Icarus. The manifest keeps it on Icarus. That existing simulator portability issue remains unresolved and its logic is not included in the merged Verilator coverage.

Logs and a portable summary are in `docs/validation/`. GitHub Actions has been configured but has not run remotely in this session. The branch must be published through an authenticated GitHub connection first.
