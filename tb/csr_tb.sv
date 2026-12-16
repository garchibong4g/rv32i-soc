`timescale 1ns/1ps
module csr_tb;
  logic clk=0; always #5 clk=~clk;
  logic rst=1, sel=0, we=0;
  logic [5:0] addr=0;
  logic [31:0] wdata=0, rdata;
  logic [3:0] wstrb=0;
  logic [31:0] values [16];
  logic [31:0] sets [16];
  logic [31:0] observed [16];
  logic pulses [16];
  logic [31:0] model [16];
  logic [31:0] mask;
  int index, seed, dummy;
  example16_csr dut (
    .clk,.rst,.sel,.we,.addr,.wdata,.wstrb,.rdata,
    .reg0_q(observed[0]),
    .reg1_i(values[1]),
    .reg2_q(observed[2]),
    .reg2_set(sets[2]),
    .reg3_wr(pulses[3]),
    .reg3_data(observed[3]),
    .reg4_q(observed[4]),
    .reg5_i(values[5]),
    .reg6_q(observed[6]),
    .reg6_set(sets[6]),
    .reg7_wr(pulses[7]),
    .reg7_data(observed[7]),
    .reg8_q(observed[8]),
    .reg9_i(values[9]),
    .reg10_q(observed[10]),
    .reg10_set(sets[10]),
    .reg11_wr(pulses[11]),
    .reg11_data(observed[11]),
    .reg12_q(observed[12]),
    .reg13_i(values[13]),
    .reg14_q(observed[14]),
    .reg14_set(sets[14]),
    .reg15_wr(pulses[15]),
    .reg15_data(observed[15])
  );
  initial begin
    if (!$value$plusargs("SEED=%d",seed)) seed=1;
    dummy=$urandom(seed);
    for (int j=0;j<16;j++) begin values[j]=0; sets[j]=0; model[j]=0; end
    repeat(3) @(negedge clk);
    rst=0;
    for (int iteration=0;iteration<1000;iteration++) begin
      @(negedge clk);
      index=$urandom_range(0,15); addr=6'(index*4);
      sel=1; we=1; wdata=$urandom; wstrb=4'($urandom);
      mask={{8{wstrb[3]}},{8{wstrb[2]}},{8{wstrb[1]}},{8{wstrb[0]}}};
      for(int j=0;j<16;j++) begin
        values[j]=$urandom; sets[j]=$urandom;
      end
      #1;
      for(int j=3;j<16;j+=4) begin
        if(pulses[j] !== ((index==j) && (|wstrb))) $fatal(1,"FAIL WO event");
        if(observed[j] !== (wdata & mask)) $fatal(1,"FAIL WO data");
      end
      @(posedge clk);
      for(int j=0;j<16;j++) begin
        if(j%4==0 && index==j) model[j]=(model[j]&~mask)|(wdata&mask);
        if(j%4==2) begin
          if(index==j) model[j]=model[j]&~(wdata&mask);
          model[j]=model[j]|sets[j];
        end
      end
      #1;
      for(int j=0;j<16;j++)
        if((j%4==0 || j%4==2) && observed[j] !== model[j]) $fatal(1,"FAIL stored reg %0d",j);
      // Read during the same cycle, before another state update.
      we=0; #1;
      case(index%4)
        0,2: if(rdata !== model[index]) $fatal(1,"FAIL stored read");
        1: if(rdata !== values[index]) $fatal(1,"FAIL RO read");
        3: if(rdata !== 0) $fatal(1,"FAIL WO read");
      endcase
      sel=0; #1;
      if(rdata !== 0) $fatal(1,"FAIL deselected read");
      // Clear set inputs before the next edge.
      for(int j=0;j<16;j++) sets[j]=0;
    end
    @(negedge clk); rst=1; sel=1; we=1; addr=12; wstrb=15;
    #1; if(pulses[3]) $fatal(1,"FAIL write event during reset");
    @(posedge clk); #1;
    for(int j=0;j<16;j++)
      if((j%4==0 || j%4==2) && observed[j] !== 0) $fatal(1,"FAIL reset");
    $display("CSR TB: PASS seed=%0d operations=1000",seed);
    $finish;
  end
  initial begin #100000; $fatal(1,"TIMEOUT"); end
endmodule
