"""collects the finished mod in build/pak and lists it in build/pack.txt. It holds our own work only, under names Stray does not use: what it needs of Stray's is
found in the player's own game while that runs. Only the two blueprints in Technical/ replace files of Stray's"""
import os,shutil
from addref import addref
from exports import parse
H=os.environ['OZZY_HOME']; T=os.environ['OZZY_TARGET']; W=f'Saved/Cooked/{T}/Hk_project/Content/'; M='Hk_project/'+W; D='build/dress/'+W; O='build/pak/'; C='Character/Cat/'; shutil.rmtree(O,ignore_errors=True); have=[]
def put(f,a,u): os.makedirs(os.path.dirname(O+f),exist_ok=True); open(O+f+'.uasset','wb').write(a); open(O+f+'.uexp','wb').write(u); have.append(f)
rd=lambda p:(open(p+'.uasset','rb').read(),open(p+'.uexp','rb').read())
def rename(b,o,n): assert len(o)==len(n) and o+b'\0' in b; return b.replace(o+b'\0',n+b'\0')
p=M+C+'Mesh/SKM_Cat'; E=parse(p+'.uasset')[3]; k=max(range(len(E)),key=lambda i:E[i][3])+1
a,u=addref(p,{k:[('PostProcessAnimBlueprint','/Script/Engine','AnimBlueprintGeneratedClass','/Game/'+C+'Ozzy/ABP_Ozzy.ABP_Ozzy_C')]}); put(C+'Mesh/SKM_Ozz',rename(a,b'SKM_Cat',b'SKM_Ozz'),u)
a,u=rd(M+C+'Mesh/Cat_Furmesh'); put(C+'Mesh/Ozz_Furmesh',rename(a,b'Cat_Furmesh',b'Ozz_Furmesh'),u)
for f in 'Iris Body Head Fur FurGrowth Flat Pack Hull'.split(): put(C+'Ozzy/T_Ozzy'+f,*rd(M+C+'Ozzy/T_Ozzy'+f))
put(C+'Ozzy/T_OzzyHair',*rd(f'build/patched/{T}/'+C+'Ozzy/T_OzzyHair'))
for f in 'M_OzzyHairB M_OzzySkinB M_OzzyEyeB M_OzzyNone M_OzzyFringe MI_OzzyHair MI_OzzyEye MI_OzzyFringe MI_OzzyBody MI_OzzyHead'.split(): put(C+'Material/'+f,*rd(M+C+'Material/'+f))
for f in (C+'Ozzy/ABP_Ozzy',C+'Ozzy/BP_Ozzy','Technical/BP_HKPlayerCameraManager','Technical/BP_MenuPlayerController'): put(f,*rd(D+f))
open('build/pack.txt','w',newline='\n').write(''.join(f'"{H}/{O}{f}.{e}" "../../../Hk_project/Content/{f}.{e}"\n' for f in have for e in ('uasset','uexp')))
need={n[6:] for f in have for n in parse(O+f+'.uasset')[1] if n.startswith('/Game/')}-set(have); print("needed from the player's own Stray:",*sorted(need))
