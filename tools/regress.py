#!/usr/bin/env python3
"""Compile tests, run reproducible seeds and merge Verilator code coverage."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FAIL=re.compile(r'\b(?:FAIL\w*|TIMEOUT|ERROR|FATAL)\b',re.I)


def passed(returncode,log,marker):
    return returncode==0 and marker in log and not FAIL.search(log)


def command(args,log,cwd,timeout):
    try:
        p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=timeout)
        code,output=p.returncode,p.stdout
    except subprocess.TimeoutExpired as e:
        code=124; output=(e.stdout or b'')
        if isinstance(output,bytes): output=output.decode(errors='replace')
        output+='\nTIMEOUT: process exceeded runner limit\n'
    except OSError as e:
        code=127; output=f'ERROR: {e}\n'
    log.parent.mkdir(parents=True,exist_ok=True); log.write_text(output)
    return code,output


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--test-list',default=str(ROOT/'tests/regression.json'))
    p.add_argument('--out',default=str(ROOT/'build/regression'))
    p.add_argument('--tests',nargs='+'); p.add_argument('--seeds',nargs='+',type=int)
    p.add_argument('--timeout',type=int,default=60); p.add_argument('--jobs',type=int,default=2)
    a=p.parse_args(); out=Path(a.out).resolve(); out.mkdir(parents=True,exist_ok=True)
    if a.timeout<=0 or a.jobs<=0: p.error('Timeout and jobs must be positive')
    if a.seeds is not None and (not a.seeds or any(s<1 or s>2147483647 for s in a.seeds) or len(set(a.seeds))!=len(a.seeds)):
        p.error('Seeds must be distinct positive 31-bit integers')
    for old in ['coverage.dat','coverage.info','summary.json']:
        (out/old).unlink(missing_ok=True)
    if (out/'annotated').exists(): shutil.rmtree(out/'annotated')
    tests=json.loads(Path(a.test_list).read_text())
    if a.tests:
        missing=set(a.tests)-{t['name'] for t in tests}
        if missing: p.error('Unknown tests: '+', '.join(sorted(missing)))
        tests=[t for t in tests if t['name'] in a.tests]
    rows=[]; covers=[]; started=time.time()
    for t in tests:
        name=t['name']; top=t['top']; directory=out/name
        simulator=t.get('simulator','verilator')
        if simulator not in ('verilator','iverilog'): p.error('Unsupported simulator '+simulator)
        directory.mkdir(parents=True,exist_ok=True)
        main_cpp=directory/'main.cpp'
        main_cpp.write_text(f'''#include "V{top}.h"
#include "verilated.h"
#include "verilated_cov.h"
#include <memory>
int main(int argc, char** argv) {{
    auto context = std::make_unique<VerilatedContext>();
    context->commandArgs(argc, argv);
    auto model = std::make_unique<V{top}>(context.get());
    while (!context->gotFinish()) {{
        model->eval();
        if (!model->eventsPending()) break;
        context->time(model->nextTimeSlot());
    }}
    model->final();
    context->coveragep()->write("coverage.dat");
    return context->gotFinish() ? 0 : 2;
}}
''')
        obj=directory/'obj'
        cmd=['verilator','--cc','--exe','--build','--timing','--assert','--coverage',
             '-Wno-fatal','--top-module',top,'--Mdir',str(obj),'-j',str(a.jobs),
             *[str(ROOT/f) for f in t['sources']],str(main_cpp)]
        if simulator=='iverilog':
            cmd=['iverilog','-g2012','-s',top,'-o',str(directory/'test.vvp'),*[str(ROOT/f) for f in t['sources']]]
        rc,log=command(cmd,directory/'compile.log',ROOT,300)
        if rc:
            rows.append(dict(test=name,status='COMPILE_FAIL',log=str(directory/'compile.log')))
            print(name,'COMPILE_FAIL',flush=True); continue
        for seed in (a.seeds if a.seeds is not None else t.get('seeds',[1])):
            # Legacy readmemh paths are relative to sim. Use a fresh directory
            # with a sibling sw link to preserve those paths for every seed.
            run=directory/f'seed_{seed}'/'sim'; run.mkdir(parents=True,exist_ok=True)
            sw=run.parent/'sw'
            if not sw.exists(): sw.symlink_to(ROOT/'sw',target_is_directory=True)
            cov=run/'coverage.dat'; cov.unlink(missing_ok=True)
            run_cmd=([str(obj/f'V{top}'),f'+verilator+seed+{seed}',f'+SEED={seed}'] if simulator=='verilator' else ['vvp',str(directory/'test.vvp'),f'+SEED={seed}'])
            rc,log=command(run_cmd,run/'run.log',run,a.timeout)
            ok=passed(rc,log,t['pass_marker']) and (simulator=='iverilog' or (cov.exists() and cov.stat().st_size>0))
            rows.append(dict(test=name,seed=seed,simulator=simulator,status='PASS' if ok else 'FAIL',returncode=rc,log=str(run/'run.log')))
            if ok and simulator=='verilator': covers.append(str(cov))
            print(name,seed,rows[-1]['status'],flush=True)
    coverage_ok=not any(t.get('simulator','verilator')=='verilator' for t in tests)
    if covers:
        rc,_=command(['verilator_coverage','--write',str(out/'coverage.dat'),*covers],out/'coverage_merge.log',ROOT,60)
        rc2,_=command(['verilator_coverage','--write-info',str(out/'coverage.info'),*covers],out/'coverage_info.log',ROOT,60)
        rc3,_=command(['verilator_coverage','--annotate',str(out/'annotated'),*covers],out/'coverage_annotate.log',ROOT,60)
        coverage_ok=rc==rc2==rc3==0
    summary=dict(results=rows,coverage_ok=coverage_ok,elapsed_seconds=round(time.time()-started,2))
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    return 0 if rows and all(r['status']=='PASS' for r in rows) and coverage_ok else 1

if __name__=='__main__': sys.exit(main())
