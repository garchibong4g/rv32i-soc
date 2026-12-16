import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/'tools'/f'{name}.py')
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
reggen=load('reggen'); regress=load('regress')

class GeneratorTests(unittest.TestCase):
    def setUp(self): self.spec=json.loads((ROOT/'regs/accel.json').read_text())
    def test_reproducible(self):
        for filename in ['accel.json','example16.json']:
            for path,content in reggen.render(json.loads((ROOT/'regs'/filename).read_text())).items():
                self.assertEqual((ROOT/path).read_text(),content)
    def test_duplicate(self):
        self.spec['registers'][1]['offset']=0
        with self.assertRaises(ValueError): reggen.render(self.spec)
    def test_invalid(self):
        for field,value in [('width',0),('width',33),('offset',3),('offset',32),('offset',-4),('reset',256),('access','BAD'),('name','x;')]:
            with self.subTest(field=field,value=value):
                s=copy.deepcopy(self.spec); s['registers'][0][field]=value
                with self.assertRaises(ValueError): reggen.render(s)
    def test_fields(self):
        self.spec['registers'][0]['fields']=[dict(name='A',lsb=0,width=4),dict(name='B',lsb=3,width=2)]
        with self.assertRaises(ValueError): reggen.render(self.spec)
    def test_stale_check(self):
        with tempfile.TemporaryDirectory() as d:
            args=[sys.executable,str(ROOT/'tools/reggen.py'),str(ROOT/'regs/accel.json'),'--root',d]
            subprocess.run(args,check=True)
            self.assertEqual(subprocess.run(args+['--check'],capture_output=True).returncode,0)
            (Path(d)/'sw/fw/accel_csr.h').write_text('stale')
            self.assertNotEqual(subprocess.run(args+['--check'],capture_output=True).returncode,0)
    def test_narrow_register_reset_and_strobes(self):
        spec=dict(name='narrow_csr',address_width=4,registers=[
            dict(name='VALUE',offset=0,width=12,access='RW',reset=0xABC),
            dict(name='FLAGS',offset=4,width=4,access='W1C',reset=5)])
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for rel,content in reggen.render(spec).items():
                path=root/rel; path.parent.mkdir(parents=True,exist_ok=True); path.write_text(content)
            tb=root/'tb.sv'
            tb.write_text("""module narrow_tb;
logic clk=0; always #5 clk=~clk;
logic rst=1,sel=0,we=0; logic [3:0] addr=0,wstrb=0;
logic [31:0] wdata=0,rdata; logic [11:0] value_q;
logic [3:0] flags_q,flags_set=0;
narrow_csr dut(.*);
initial begin
#11; if(value_q!==12'habc || flags_q!==5) $fatal(1,"reset");
rst=0;sel=1;we=1;wdata=32'h12345678;wstrb=1;
#10; if(value_q!==12'ha78) $fatal(1,"low byte");
wstrb=2; #10; if(value_q!==12'h678) $fatal(1,"high byte");
we=0; #1; if(rdata!==32'h678) $fatal(1,"zero extension");
addr=4;we=1;wdata=5;wstrb=1;flags_set=4;
#10; if(flags_q!==4) $fatal(1,"set priority");
flags_set=0;we=0;addr=12; #1; if(rdata!==0) $fatal(1,"unmapped");
$display("PASS");$finish;
end
endmodule
""")
            subprocess.run(['iverilog','-g2012','-s','narrow_tb','-o',str(root/'test.vvp'),str(root/'rtl/generated/narrow_csr.sv'),str(tb)],check=True,capture_output=True)
            result=subprocess.run(['vvp',str(root/'test.vvp')],check=True,capture_output=True,text=True)
            self.assertIn('PASS',result.stdout)
    def test_failure_detection(self):
        self.assertTrue(regress.passed(0,'TB PASS','TB PASS'))
        for rc,text in [(1,'TB PASS'),(0,'TIMEOUT\nTB PASS'),(0,'FAILURES\nTB PASS'),(0,'no marker')]:
            self.assertFalse(regress.passed(rc,text,'TB PASS'))
    def test_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            rc,log=regress.command([sys.executable,'-c','import time; time.sleep(3)'],Path(d)/'log',d,.05)
            self.assertEqual(rc,124); self.assertIn('TIMEOUT',log)
    def test_c_header(self):
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'test.c'
            source.write_text('#include "accel.h"\n_Static_assert(A_RES0 == 16, "offset");\n_Static_assert(CTRL_START == 1, "mask");\nint main(void){return 0;}\n')
            subprocess.run(['cc','-std=c11','-Werror','-fsyntax-only','-I',str(ROOT/'sw/fw'),str(source)],check=True)

if __name__=='__main__': unittest.main()
