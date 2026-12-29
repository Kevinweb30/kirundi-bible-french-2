import json,sys,shutil
name,books,per=sys.argv[1],sys.argv[2].split(),int(sys.argv[3]); todo=[];n=0
for b in books:
    shutil.copy(f'/home/claude/thai/data/books/{b}.json',f'th/text/{b}.json')
    for c,x in json.load(open(f'th/text/{b}.json'))['chapters'].items():
        todo.append([b,int(c),0]); n+=24
        for i,v in enumerate(x['verses'],1):
            if v: todo.append([b,int(c),i]); n+=len(v)+12
json.dump({'name':name,'shards':-(-n//per),'prev':[],'todo':todo},open('th/job.json','w')); print(name,len(todo),-(-n//per))
