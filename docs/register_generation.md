# Register generation and automated regression

## Scope

The accelerator in the public repository has eight registers at offsets 0x00 through 0x1C. The 16 weights loaded into the systolic array are sequential writes to one WEIGHT register. They are not sixteen separately addressed registers.

`regs/accel.json` is the source of truth for the existing map. `regs/example16.json` is a separate sixteen-register verification fixture that exercises RW, RO, W1C and WO behavior. The integrated accelerator retains its original eight-register map and its existing module interface.

## Generate and check

From the repository root run

```bash
python3 tools/reggen.py regs/accel.json
python3 tools/reggen.py regs/example16.json
python3 tools/reggen.py regs/accel.json --check
python3 -m unittest discover -s tests -v
```

Each input generates a SystemVerilog module under `rtl/generated`, a C header under `sw/fw`, and a Markdown table under `docs`. JSON is supported with Python's standard library. There are no template or YAML dependencies. Generated files are checked in, so the existing Makefile works without a generation step.

Schema properties include `name`, `address_width`, and `registers`. Each register declares `name`, byte `offset`, `width`, `access`, optional `reset`, and optional `fields`. Each field declares `name`, `lsb` and `width`. Fields provide named masks and shifts. Access and reset semantics apply at register level. The generator rejects duplicate names, overlapping or unaligned offsets, invalid widths and resets, malformed identifiers, out-of-range fields, and overlapping fields.

RW registers store byte-enabled writes. RO registers use external hardware inputs. W1C registers accept hardware set inputs, with hardware set taking priority over simultaneous clearing. WO registers provide combinational write events and masked data. The parent module consumes those events at a clock edge, preserving the original accelerator timing. Unmapped or WO reads return zero. RO writes are ignored.

## Integration

`rtl/nn_accel.sv` instantiates `accel_csr` for decode and read multiplexing. Its buffers and compute FSM remain in the parent module. `sw/fw/accel.h` retains its existing firmware names as aliases to generated definitions. The existing firmware binary is unchanged.

The original simple register interface has no byte-strobe input. Integration ties the generated module's strobes high, preserving the existing behavior. The generic generated CSR bank supports byte strobes and is tested for them. The existing AXI wrappers still ignore WSTRB and still accept AW/W together. This change does not repair or certify those pre-existing protocol limitations. The current N=4 register layout is preserved.

## Regression and coverage

Install Verilator 5.x, Icarus Verilog, a C++ compiler, make, and Python 3.10 or later. Run

```bash
make -C sim bus axi-all socprog
python3 tools/regress.py
python3 tools/regress.py --tests stall csr --seeds 10 11 12
```

The JSON test list specifies source files, top modules, seeds, and required final pass markers. The manifest can select Verilator or Icarus per test. The runner builds once per test, runs each seed in a separate directory, applies timeouts, rejects failure messages even when simulation exits with code zero, and requires a pass marker plus a nonempty coverage file for Verilator tests. Each invocation starts fresh coverage files. Existing testbenches are retained.

The runner enables Verilator assertions and code coverage, writes coverage from a C++ timing harness, merges successful runs, and creates `coverage.dat`, an LCOV-compatible `coverage.info`, annotated sources and `summary.json` under `build/regression`. This is code coverage. No functional-coverage percentage is claimed. Coverage includes testbench instrumentation as well as RTL, so scope any metrics appropriately.

The sixteen-register CSR testbench performs 1,000 randomized operations per seed with an independent register scoreboard. It checks readback, RO behavior, byte strobes, WO events, W1C set/clear priority, deselection and reset. The accelerator stall test varies simulator random seeds using Verilator's seed argument. Directed tests run once by default.

The workflow runs on push, pull request and manual dispatch. It checks generated-file freshness, Python tools, all six legacy Icarus tests and the seeded Verilator regression. Logs and merged coverage are uploaded even if a later step fails. GitHub execution requires this branch to be pushed to a repository with Actions enabled.

## References

- [Verilator coverage collection](https://verilator.org/guide/latest/simulating.html)
- [Verilator coverage merge and export](https://verilator.org/guide/latest/exe_verilator_coverage.html)

### Existing firmware test portability

The unmodified upstream commit `fea1441` fails `soc_prog_tb` under Verilator 5.032, reporting mailbox `bad0bad0` at cycle 213. The modified design reports the same failure in that simulator. Both pass in Icarus 12.0. The regression manifest therefore explicitly selects Icarus for this test. It remains a required passing check and contributes no Verilator coverage. The underlying CPU/firmware simulator discrepancy is unresolved.
