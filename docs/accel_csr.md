# accel_csr register map

Offsets are bytes. Unmapped and WO reads return zero. RO writes are ignored.
RW writes honor byte strobes. W1C hardware set wins over a simultaneous software clear.
WO outputs are combinational write events consumed on the rising clock edge.
RO values and their reset behavior are supplied by the surrounding hardware.
Fields describe bit layout. Access and reset policy apply to the whole register.

| Register | Offset | Width | Access | Reset |
|---|---:|---:|---|---:|
| WEIGHT | 0x00 | 8 | WO | 0x0 |
| ACT | 0x04 | 8 | WO | 0x0 |
| CTRL | 0x08 | 2 | WO | 0x0 |
| STATUS | 0x0C | 2 | RO | 0x0 |
| RESULT0 | 0x10 | 32 | RO | 0x0 |
| RESULT1 | 0x14 | 32 | RO | 0x0 |
| RESULT2 | 0x18 | 32 | RO | 0x0 |
| RESULT3 | 0x1C | 32 | RO | 0x0 |

| Register | Field | Bits |
|---|---|---|
| CTRL | START | 0:0 |
| CTRL | RSTCNT | 1:1 |
| STATUS | DONE | 0:0 |
| STATUS | BUSY | 1:1 |
