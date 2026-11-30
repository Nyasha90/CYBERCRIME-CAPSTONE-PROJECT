import subprocess,re,json
SECT=512; CL=4096
files={'REPORT.TXT':(4,1092),'NOTES.TXT':(5,5400)}
res={}
for n,(inode,size) in files.items():
    d=subprocess.run(['icat','-s','disk.img',str(inode)],capture_output=True).stdout
    alloc=len(d)
    ram_end=((size+SECT-1)//SECT)*SECT
    ram=d[size:ram_end]; drive=d[ram_end:alloc]; slack=d[size:alloc]
    nz=lambda b:sum(1 for x in b if x)
    hit=[m.start()+size for m in re.finditer(rb'CONFIDENTIAL',slack)]
    res[n]=dict(inode=inode,size=size,allocated=alloc,clusters=alloc//CL,slack_total=len(slack),
      ram_slack=len(ram),ram_nonzero=nz(ram),drive_slack=len(drive),drive_nonzero=nz(drive),
      conf_hits=len(hit),first_hit=hit[0] if hit else None,
      leaked_pct=round(100*nz(slack)/len(slack),1))
    open(f'{n}.slack','wb').write(slack)
print(json.dumps(res,indent=1))
