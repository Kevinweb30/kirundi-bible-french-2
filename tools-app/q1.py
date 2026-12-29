import json,sys
name,b,per=sys.argv[1],sys.argv[2],3000
d=json.load(open(f'th/text/{b}.json'))['chapters']; todo=[];n=0
for c,x in d.items():
    todo.append([b,int(c),0]); n+=24
    for i,v in enumerate(x['verses'],1):
        if v: todo.append([b,int(c),i]); n+=len(v)+12
json.dump({'name':name,'shards':-(-n//per),'prev':[],'todo':todo},open('th/job.json','w')); print(name,len(todo),'pieces',-(-n//per),'parts')
