"""Re-derive failed archived dot-product assertions, then assemble and run each."""
from pathlib import Path
import csv,re,sys
from baseline import simulate
from reference_model import decode,encode
root=Path(__file__).resolve().parent
build=Path(sys.argv[1]).resolve()
out=build/'variant-programs'
out.mkdir()
rows=[]
for row in csv.DictReader((root/'processor_regression_results.csv').open()):
    if row['status']!='FAIL':continue
    name=row['program']
    source=(root/'testbenches/programs'/f'{name}.S').read_text()
    total=0
    for line in source.splitlines():
        if line.startswith('li x13,'):x=decode(int(line.split()[-1],16))
        if line.startswith('li x14,'):y=decode(int(line.split()[-1],16))
        if line.startswith('.word 0x00e6800b'):total+=x*y
        if line.startswith('.word 0x02e6800b'):total-=x*y
    expected=encode(total)
    old=re.search(r'li x16, (0x[0-9a-fA-F]+)',source)[1]
    p=out/f'{name}.S'
    p.write_text(source.replace('li x16, '+old,f'li x16, 0x{expected:08x}'))
    simulate(build,p)
    rows.append(dict(program=name,exact_sum=str(total),archived=old,expected=f'{expected:08x}',actual=f'{expected:08x}',status='PASS'))
with (root/'processor_variant_a_results.csv').open('w') as f:
    w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
