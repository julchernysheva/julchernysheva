"""Check presence of research notes. Never infer feasibility from completeness."""
import json, sys
from pathlib import Path
fields='question scene baseline sources base mechanism1 mechanism2 chain action removal gap counterevidence horizon comparison falsifier impact ethics'.split()
zones=('ближняя','промежуточная','красная','не определена')
parts=('base','mechanism1','mechanism2')
def norm(v):
    return ''.join(c for c in v.casefold() if c.isalnum()) if isinstance(v,str) else ''

channels=('github','hse','trends','graph','researcher')
def gate(row):
    logs=row.get('tools')
    if not isinstance(logs,dict): logs={}
    gaps=[]
    for name in channels:
        log=logs.get(name)
        if not isinstance(log,dict) or log.get('status')!='checked' or not all(norm(log.get(k)) for k in ('evidence','finding')):
            gaps.append('tools.'+name)
    if gaps: return 'поиск не завершён',gaps

    decisions=row.get('necessity')
    if not isinstance(decisions,dict):
        decisions={}
    missing=[]
    seen=set()
    for key in parts:
        name=norm(row.get(key))
        if not name:
            missing.append(key)
        elif name in seen:
            return 'отклонить',['дублирование '+key]
        seen.add(name)
        entry=decisions.get(key)
        if not isinstance(entry,dict):
            entry={}
        if entry.get('status')=='replaceable':
            return 'отклонить',[key]
        if entry.get('status')!='required' or not norm(entry.get('reason')):
            missing.append('necessity.'+key)
    return ('доработать',missing) if missing else ('перейти к прогнозу',[])

def check(row):
    missing=[k for k in fields if not isinstance(row.get(k),str) or not row[k].strip()]
    if row.get('zone') not in zones:
        missing.append('zone')
    if row.get('misrepresented') or row.get('already_possible') or row.get('wrong_question'):
        return 'отклонить',missing
    status,issues=gate(row)
    if issues:
        return status,issues+missing
    return ('доработать' if missing else 'проверить вручную'),missing
def test():
    row={k:'example' for k in fields}
    row['zone']='красная'
    row['tools']={k:dict(status='checked',evidence='test',finding='test') for k in channels}
    row.update({key:key for key in parts})
    row['necessity']={key:dict(status='required',reason='loss '+key) for key in parts}
    cases=[(dict(row,zone=z),'проверить вручную') for z in zones]
    cases += [(dict(row,**{k:''}),'доработать') for k in fields+['zone']]
    cases += [(dict(row,**{k:True}),'отклонить') for k in ('wrong_question','misrepresented','already_possible')]
    cases.append((dict(row,mechanism2=' MECHANISM1! '),'отклонить'))
    cases.append((dict(row,necessity=None),'доработать'))
    for key in parts:
        for state,why,expected in [('replaceable','same','отклонить'),('unknown','unclear','доработать'),('required',' ','доработать')]:
            decision={**row['necessity'],key:dict(status=state,reason=why)}
            cases.append((dict(row,necessity=decision),expected))
    for key in channels:
        for missing in ('status','evidence','finding'):
            logs={**row['tools'],key:{**row['tools'][key],missing:''}}
            cases.append((dict(row,tools=logs),'поиск не завершён'))
    for record,result in cases:
        if check(record)[0]!=result: raise ValueError(record)
    print(len(cases),'checks passed')
if __name__=='__main__':
    if len(sys.argv)==1: test()
    else:
        preflight=sys.argv[1]=='--gate'
        records=json.loads(Path(sys.argv[-1]).read_text(encoding='utf-8'))
        stop=not records
        for record in records:
            status,issues=(gate if preflight else check)(record)
            print(record.get('question',''),status,issues)
            stop |= status not in ('перейти к прогнозу','проверить вручную')
        sys.exit(int(stop))
