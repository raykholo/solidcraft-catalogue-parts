"""Make the kit's reported parser differences fail the job."""
import json, sys
r=json.load(open(sys.argv[1]))
errors=[]
for row in r['refusals']:
    if row['python'] != row['parametric']: errors.append(row)
for key in ('descriptions','roundtrip'):
    errors += [row for row in r[key] if not row['same']]
for row in r['codes']:
    if any(k in row.get('parametric',{}) for k in ('error','refused')): errors.append(row)
if errors:
    print(json.dumps(errors,indent=2)); sys.exit(1)
print('Ordering parity and round trips passed')
