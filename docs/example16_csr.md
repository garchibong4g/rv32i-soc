# example16_csr register map

Offsets are bytes. Unmapped and WO reads return zero. RO writes are ignored.
RW writes honor byte strobes. W1C hardware set wins over a simultaneous software clear.
WO outputs are combinational write events consumed on the rising clock edge.
RO values and their reset behavior are supplied by the surrounding hardware.
Fields describe bit layout. Access and reset policy apply to the whole register.

| Register | Offset | Width | Access | Reset |
|---|---:|---:|---|---:|
| REG0 | 0x00 | 32 | RW | 0x0 |
| REG1 | 0x04 | 32 | RO | 0x0 |
| REG2 | 0x08 | 32 | W1C | 0x0 |
| REG3 | 0x0C | 32 | WO | 0x0 |
| REG4 | 0x10 | 32 | RW | 0x0 |
| REG5 | 0x14 | 32 | RO | 0x0 |
| REG6 | 0x18 | 32 | W1C | 0x0 |
| REG7 | 0x1C | 32 | WO | 0x0 |
| REG8 | 0x20 | 32 | RW | 0x0 |
| REG9 | 0x24 | 32 | RO | 0x0 |
| REG10 | 0x28 | 32 | W1C | 0x0 |
| REG11 | 0x2C | 32 | WO | 0x0 |
| REG12 | 0x30 | 32 | RW | 0x0 |
| REG13 | 0x34 | 32 | RO | 0x0 |
| REG14 | 0x38 | 32 | W1C | 0x0 |
| REG15 | 0x3C | 32 | WO | 0x0 |

| Register | Field | Bits |
|---|---|---|
