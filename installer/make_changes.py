"""make_changes.py <Stray Content folder> <build/patched> <output>: what Ozzy changes in Stray's own files, as copy and insert steps. The result holds only the inserted bytes, none of Stray's files"""
import sys,os,gzip,struct,hashlib
X,P,OUT=sys.argv[1:4]; G='Hk_project/Content/'; K=12; sha=lambda b:hashlib.sha1(b).hexdigest().upper(); s7=lambda t:bytes([len(t)])+t.encode() if len(t)<128 else bytes([len(t)&127|128,len(t)>>7])+t.encode()
RENAMED={'SKM_Ca0':'SKM_Cat','Cat_Furmes0':'Cat_Furmesh','Bp_Cat_Cinemati0':'Bp_Cat_Cinematic'}; OWN={'T_OzzyHair'}
def steps(a,b):
    if a==b: return [(0,len(b),b'')]
    at={}
    for i in range(len(a)-K,-1,-1): at.setdefault(a[i:i+K],[]).append(i)
    o=[]; i=lit=0; shift=0
    while i<len(b):
        best=(0,0); c=at.get(b[i:i+K],())
        for j in ([i-shift] if i-shift>=0 and a[i-shift:i-shift+K]==b[i:i+K]!=b'' else [])+list(c[-8:]):
            n=0
            while n<len(b)-i and j+n<len(a):
                m=min(4096,len(b)-i-n,len(a)-j-n)
                if a[j+n:j+n+m]==b[i+n:i+n+m]: n+=m; continue
                while a[j+n]==b[i+n]: n+=1
                break
            if n>best[0]: best=(n,j)
        if best[0]>=K:
            if lit<i: o.append((-1,i-lit,b[lit:i]))
            o.append((best[1],best[0],b'')); shift=i-best[1]; i+=best[0]; lit=i
        else: i+=1
    if lit<i: o.append((-1,i-lit,b[lit:i]))
    return o
R=[]; new=0
for d,_,fs in os.walk(P):
    for f in sorted(fs):
        s,e=os.path.splitext(f)
        if s in OWN: continue
        r=os.path.relpath(d,P).replace('\\','/')+'/'; b=open(d+'/'+f,'rb').read(); a=open(f'{X}/{r}{RENAMED.get(s,s)}{e}','rb').read(); q=steps(a,b); k=sum(len(t) for *_,t in q); new+=k; R.append(s7(G+r+RENAMED.get(s,s)+e)+s7(G+r+f)+s7(sha(a))+s7(sha(b))+struct.pack('<2i',len(b),len(q))+b''.join(struct.pack('<2i',j,n)+t for j,n,t in q)); print(f'{len(b):9d} bytes, {k:6d} ours  {f}')
with open(OUT,'wb') as g: g.write(gzip.compress(b'OZZ1'+struct.pack('<i',len(R))+b''.join(R),mtime=0))
print(len(R),'files,',new,'bytes of our own,',os.path.getsize(OUT),'bytes packed')
