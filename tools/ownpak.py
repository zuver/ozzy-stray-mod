"""collects the finished mod in build/pak and lists it in build/pack.txt. It holds our own work only, under names Stray does not use: what it needs of Stray's is
found in the player's own game while that runs. Only the two blueprints in Technical/ replace files of Stray's"""
import os,shutil,struct
from addref import addref
from exports import parse
H=os.environ['OZZY_HOME']; W='Saved/Cooked/WindowsNoEditor/Hk_project/Content/'; M='Hk_project/'+W; D='build/dress/'+W; O='build/pak/'; C='Character/Cat/'; shutil.rmtree(O,ignore_errors=True); have=[]
def put(f,a,u): os.makedirs(os.path.dirname(O+f),exist_ok=True); open(O+f+'.uasset','wb').write(a); open(O+f+'.uexp','wb').write(u); have.append(f)
rd=lambda p:(open(p+'.uasset','rb').read(),open(p+'.uexp','rb').read())
def rename(b,o,n): assert len(o)==len(n) and o+b'\0' in b; return b.replace(o+b'\0',n+b'\0')
p=M+C+'Mesh/SKM_Cat'; E=parse(p+'.uasset')[3]; k=max(range(len(E)),key=lambda i:E[i][3])+1
a,u=addref(p,{k:[('PostProcessAnimBlueprint','/Script/Engine','AnimBlueprintGeneratedClass','/Game/'+C+'Ozzy/ABP_Ozzy.ABP_Ozzy_C')]}); put(C+'Mesh/SKM_Ozz',rename(a,b'SKM_Cat',b'SKM_Ozz'),u)
def once(d,nid):
    """his two million hair points are worked out while they are drawn. Left to itself Stray does it in an extra pass for every picture, also when he is not in view, and keeps a copy of them: .6 ms and 80 MB on the graphics card"""
    e=lambda n:struct.pack('<2i',nid(n),0); t=e('SkinCacheUsage')+e('EnumProperty')+struct.pack('<2i',8,0)+e('ESkinCacheUsage')+b'\0'; assert d.count(t+e('ESkinCacheUsage::Auto'))==1; return d.replace(t+e('ESkinCacheUsage::Auto'),t+e('ESkinCacheUsage::Disabled'))
put(C+'Mesh/SKM_Ozz',*addref(O+C+'Mesh/SKM_Ozz',data={k:once})); have.pop()      # listed already
a,u=rd(M+C+'Mesh/Cat_Furmesh'); put(C+'Mesh/Ozz_Furmesh',rename(a,b'Cat_Furmesh',b'Ozz_Furmesh'),u)
for f in 'Iris Body Head Fur FurGrowth Flat Pack Hull'.split(): put(C+'Ozzy/T_Ozzy'+f,*rd(M+C+'Ozzy/T_Ozzy'+f))
put(C+'Ozzy/T_OzzyHair',*rd('build/patched/'+C+'Ozzy/T_OzzyHair'))
for f in 'M_OzzyHairB M_OzzySkinB M_OzzyEyeB M_OzzyFringe MI_OzzyHair MI_OzzyEye MI_OzzyFringe MI_OzzyBody MI_OzzyHead'.split():
    put(C+'Material/'+f,*rd(M+C+'Material/'+f)); a,u=rd(M.replace('Windows','Mac')+C+'Material/'+f); put(C+'ForMacOS/'+f,a.replace(b'/Cat/Material/M',b'/Cat/ForMacOS/M'),u)      # a folder each, BP_Ozzy picks
for f in (C+'Ozzy/ABP_Ozzy',C+'Ozzy/BP_Ozzy','Technical/BP_HKPlayerCameraManager','Technical/BP_MenuPlayerController'): put(f,*rd(D+f))
assert not [f for f in have if '/Material/' not in f and b'/Cat/Material/' in open(O+f+'.uasset','rb').read()],'a file loads the Windows materials on a Mac too'
open('build/pack.txt','w',newline='\n').write(''.join(f'"{H}/{O}{f}.{e}" "../../../Hk_project/Content/{f}.{e}"\n' for f in have for e in ('uasset','uexp')))
need={n[6:] for f in have for n in parse(O+f+'.uasset')[1] if n.startswith('/Game/')}-set(have); print("needed from the player's own Stray:",*sorted(need))
