import json,glob
O=[x for f in sorted(glob.glob('/home/claude/thai-test/th/heard/*.json')) for x in json.load(open(f))]; print(len(O))
print('pass in at least one',sum(any(not r[0] for r in x[2]) for x in O))
for k,t,r in sorted(O):
    if all(q[0] for q in r): print(k,'\n T',t[:200]); [print('  ',q[0],q[1],q[2][:200]) for q in r]
