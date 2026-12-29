"""Check presence of research notes. Never infer feasibility from completeness."""
import json, sys
from pathlib import Path
fields='question scene baseline sources base mechanism1 mechanism2 chain action removal gap counterevidence horizon comparison falsifier impact ethics'.split()
zones=('ближняя','промежуточная','красная','не определена')
def check(row):
    missing=[k for k in fields if not isinstance(row.get(k),str) or not row[k].strip()]
    if row.get('zone') not in zones:
        missing.append('zone')
    if row.get('misrepresented') or row.get('already_possible') or row.get('wrong_question'):
        return 'отклонить',missing
    return ('доработать' if missing else 'проверить вручную'),missing
def test():
    row={k:'example' for k in fields}
    row['zone']='красная'
    cases=[(dict(row,zone=z),'проверить вручную') for z in zones]
    cases += [(dict(row,**{k:''}),'доработать') for k in fields+['zone']]
    cases += [(dict(row,**{k:True}),'отклонить') for k in ('wrong_question','misrepresented','already_possible')]
    for record,result in cases:
        if check(record)[0]!=result: raise ValueError(record)
    print(len(cases),'checks passed')
if __name__=='__main__':
    if len(sys.argv)==1: test()
    else:
        for record in json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')):
            print(record.get('zone'),*check(record))
