"""Ozzy's own hair and skin materials: Stray's whisker material turns black fur white in sunlight"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import unreal,traceback
D='/Game/Character/Cat/'; L=unreal.EditorAssetLibrary; T=unreal.AssetToolsHelpers.get_asset_tools(); M=unreal.MaterialEditingLibrary; P=unreal.MaterialProperty; log=lambda *a: unreal.log_warning('OZZY '+' '.join(map(str,a)))
def mat(n,soft=False):      # soft: light passes a little way through white fur, so toes and locks do not throw hard black shadows on it. Black fur lets nothing through
    p=D+'Material/'+n
    if L.does_asset_exist(p): m=unreal.load_asset(p); M.delete_all_material_expressions(m)
    else: m=T.create_asset(n,D+'Material',unreal.Material,unreal.MaterialFactoryNew())
    m.set_editor_property('two_sided',True); m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED); m.set_editor_property('opacity_mask_clip_value',.3333); m.set_editor_property('used_with_skeletal_mesh',True); m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_SUBSURFACE if soft else unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    def E(c,**k):
        e=M.create_material_expression(m,getattr(unreal,'MaterialExpression'+c),-600,0)
        for a,b in k.items(): e.set_editor_property(a,b)
        return e
    def custom(code,ins,out,desc):
        e=E('Custom',code=code,description=desc,output_type=getattr(unreal.CustomMaterialOutputType,'CMOT_FLOAT%d'%out)); L_=[]
        for a,_ in ins: c=unreal.CustomInput(); c.set_editor_property('input_name',a); L_.append(c)
        e.set_editor_property('inputs',L_)
        for a,(s,o) in ins: assert M.connect_material_expressions(s,o,e,a),(desc,a)
        return e
    f=unreal.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA'); dz=E('MaterialFunctionCall'); dz.set_material_function(f)
    z=custom('return saturate((z-8.0)/8.0);',[('z',(E('PixelDepth'),''))],1,'near fade'); assert M.connect_material_expressions(z,'',dz,'Alpha Threshold') or M.connect_material_expressions(z,'',dz,'')
    return m,E,custom,dz
def put(m,e,p,o=''): assert M.connect_material_property(e,o,p),p
def put_offset(e):      # Unreal 4.27 does not show Python the input that moves points on screen, only its neighbours. The entry for Tangent, 11, stands in for it, 12, during this one call
    import ctypes; q=P.MP_TANGENT; a=ctypes.cast(id(q)+24,ctypes.POINTER(ctypes.py_object)); old=a[0]; assert (old,q.value,P.MP_NORMAL.value,P.MP_SUBSURFACE_COLOR.value)==(11,11,10,15),(old,q.value)
    try: a[0]=12; assert q.value==12; ok=M.connect_material_property(e,'',q)
    finally: a[0]=old
    assert ok and q.value==11
def pack(E,C,sink,reach):      # under Stray's backpack: his fur is pressed in as far as the map says (ue_pack.py, packmap.py), as long as Stray says that he wears it. Gives the way each point moves, and how surely it lies under the pack, for the pixels
    mc=E('CollectionParameter',collection=unreal.load_asset(D+'Fur/MC_CatFur'),parameter_name='FurBackpack'); t=E('TextureObject',texture=unreal.load_asset(D+'Ozzy/T_OzzyPack'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    v=C('''[branch] if(on<.01) return float4(0,0,0,0); float3 q=float3(P.x,-P.y,P.z-21.5); float x=(q.x+10.0)/26.0; if(x<0.0||x>1.0) return float4(0,0,0,0); float r=max(length(q.yz),.001); float2 h=Texture2DSampleLevel(T,TSampler,float2(atan2(q.y,q.z)/6.2831853+.5,(x*255.0+.5)/256.0),0).rg;
float g=r-h.y*12.0+%g, m=h.x*saturate(on)*saturate((%g-g)/1.5); return float4(-nw*m*max(g,0.0)/max(dot(float3(0,q.y,q.z)/r,float3(n.x,-n.y,n.z)),.5),m);'''%(sink,reach+1.5),[('on',(mc,'')),('P',(E('PreSkinnedPosition'),'')),('n',(E('PreSkinnedNormal'),'')),('nw',(E('VertexNormalWS'),'')),('T',(t,''))],4,'fur and skin give way under the backpack')
    a=E('ComponentMask',r=True,g=True,b=True,a=False); b=E('ComponentMask',r=False,g=False,b=False,a=True); i=E('VertexInterpolator'); assert M.connect_material_expressions(v,'',a,'') and M.connect_material_expressions(v,'',b,'') and M.connect_material_expressions(b,'',i,''); return a,i,b
def shadow(E,a,b):      # a for the picture, b for his shadow
    e=E('ShadowReplace'); assert M.connect_material_expressions(a,'',e,'Default') and M.connect_material_expressions(b,'',e,'Shadow'); return e
def tex(E,p,normal=False):
    t=unreal.load_asset(D+p); assert t,p; return E('TextureSample',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
def done(m,n): M.recompile_material(m); L.save_asset(D+'Material/'+n,False); log('material',n,'expressions',M.get_num_material_expressions(m))
def inst(n,parent,sc,tx={}):
    p=D+'Material/'+n
    m=unreal.load_asset(p) if L.does_asset_exist(p) else T.create_asset(n,D+'Material',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    M.set_material_instance_parent(m,unreal.load_asset(D+'Material/'+parent))
    for a,b in sc.items(): M.set_material_instance_scalar_parameter_value(m,a,b)
    for a,b in tx.items(): M.set_material_instance_texture_parameter_value(m,a,unreal.load_asset(D+b))
    M.update_material_instance(m); L.save_asset(p,False); log('instance',n,[(a,round(M.get_material_instance_scalar_parameter_value(m,a),3)) for a in sc])
import json; V=json.load(open(OZ+'/tools/mats.json'))
try:
    if not L.does_asset_exist(D+'Material/M_OzzyHairB') or V.get('rebuild'):
        m,E,C,dz=mat('M_OzzyHairB',True); t=tex(E,'Ozzy/T_OzzyHair'); uv=E('TextureCoordinate'); s=E('TwoSidedSign'); S=lambda n,v:(E('ScalarParameter',parameter_name=n,default_value=v),'')
        c=C('return uv.y>1.0?c*float3(.66,.655,.57)*lerp(.03,1.0,smoothstep(.42,.78,dot(normalize(n),v))):c;',[('uv',(uv,'')),('c',(t,'RGB')),('n',(E('VertexNormalWS'),'')),('v',(E('CameraVectorWS'),''))],3,'the white strip on his chin is seen from his left and from below, never from the front'); lum='float l=dot(c,float3(.2126,.7152,.0722)); float w=smoothstep(.08,.25,l); '
        put(m,C('if(uv.y<0.0) c*=float3(1.20,.922,.766); '+lum+'float3 g=lerp(c,l.xxx,gray); return lerp(g*dark*float3(1.06,1.0,.91),c*white,w);',[('uv',(uv,'')),('c',(c,'')),('gray',S('Gray',.35)),('dark',S('DarkTint',.8)),('white',S('WhiteTint',.9))],3,'colour'),P.MP_BASE_COLOR)
        put(m,C(lum+'return c*w*k;',[('c',(c,'')),('k',S('Through',.3))],3,'light through white fur'),P.MP_SUBSURFACE_COLOR); put(m,S('Thick',.93)[0],P.MP_OPACITY)
        put(m,C(lum+'return lerp(lerp(a,b,saturate(l*32.0)),d,w);',[('c',(c,'')),('a',S('ShineGap',.02)),('b',S('ShineStrand',.16)),('d',S('ShineWhite',.2))],1,'shine only on the lighter strands'),P.MP_SPECULAR)
        put(m,C('return r;',[('r',S('Rough',.58))],1,'roughness'),P.MP_ROUGHNESS)
        put(m,C('float u=frac(uv.x*8.0)*2.0-1.0; return normalize(float3(u*k,0,1))*float3(1,1,s);',[('uv',(uv,'')),('s',(s,'')),('k',S('Round',.22))],3,'slightly round locks'),P.MP_NORMAL)
        soft=C(lum+'return saturate((a-lo)/max(lerp(hi,hiw,w)-lo,.01));',[('c',(t,'RGB')),('hiw',S('SoftHiWhite',.42)),('a',(t,'A')),('lo',S('SoftLo',.10)),('hi',S('SoftHi',.62))],1,'cover')
        mv,un,_=pack(E,C,0.0,4.5); put_offset(mv); put(m,shadow(E,C('return un>.97?0.0:min(a>k?1.0:0.0,d);',[('a',(soft,'')),('d',(dz,'')),('k',S('Cut',.5)),('un',(un,''))],1,'solid edges: Stray sharpens its picture so much that dots between hair and no hair never blend'),E('Constant',r=0.0)),P.MP_OPACITY_MASK); done(m,'M_OzzyHairB')
        # hairs that are blended in: his whiskers, and those that stand alone at his outline. They write their motion too (output velocity), all across their ribbons even where nothing is to be seen (mark, just above the clip value), meant to let the game go on smoothing his edge while he moves; standing in the sun it made no visible difference
        m,E,C,dz=mat('M_OzzyFringe'); m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode',unreal.TranslucencyLightingMode.TLM_SURFACE); m.set_editor_property('output_translucent_velocity',True); m.set_editor_property('opacity_mask_clip_value',.004); m.set_editor_property('enable_separate_translucency',False)
        t=tex(E,'Ozzy/T_OzzyHair'); uv=E('TextureCoordinate'); s=E('TwoSidedSign'); S=lambda n,v:(E('ScalarParameter',parameter_name=n,default_value=v),'')
        put(m,C('if(uv.x>4.0){float n=clamp(floor(uv.y),0.0,7.0); c=.010*pow(1.75,n)*st*lerp(float3(1.26,.96,.82),float3(1.08,1.0,.95),saturate(n/3.0));} else if(uv.y<0.0) c*=float3(1.20,.922,.766); '+lum+'float3 g=lerp(c,l.xxx,gray); return lerp(g*dark*float3(1.06,1.0,.91),c*white,w)*float3(1.04,1.0,blue);',[('blue',S('Blue',.88)),('c',(t,'RGB')),('uv',(uv,'')),('st',S('SingleTone',1.0)),('gray',S('Gray',.35)),('dark',S('DarkTint',.8)),('white',S('WhiteTint',.9))],3,'colour'),P.MP_BASE_COLOR); put(m,S('Shine',.0)[0],P.MP_SPECULAR); put(m,S('Rough',.6)[0],P.MP_ROUGHNESS); put(m,C('return float3(0,0,s);',[('s',(s,''))],3,'facing'),P.MP_NORMAL)
        wk='float y=saturate((frac(uv.y*2.0)-.022)/.956), rb=y<.25?lerp(.75,1.0,y/.25):lerp(1.0,.9,(y-.25)/.75); bool one=uv.x>4.0; float hw=rb*(one?.010:(uv.x>2.0?.015:.020)*(y<.12?lerp(.22,1.0,y/.12):(y<.5?lerp(1.0,.88,(y-.12)/.38):lerp(.88,.52,(y-.5)/.5)))); float px=2.0*z/(View.ViewToClip[0][0]*View.ViewSizeAndInvSize.x); float th=one?single*(1.0-.75*y*y):hw*thick*pow(.8,clamp(floor(uv.y),0.0,6.0))*(1.0-tip*y*y); '      # hw: half width of the ribbon as modelled (cards.py: whiskers, single); th: half width of the hair drawn on it
        mv,un,_=pack(E,C,0.0,4.5); put_offset(C('if(uv.x<1.0) return mv; float3 d=p-c; float z=max(length(d),1.0); d/=z; '+wk+'float3 s=t-d*dot(t,d), q=cross(cross(n,t),d); q*=dot(q,t)<0.0?-1.0:1.0; s=dot(s,s)>.12?normalize(s):normalize(s+q+float3(0,0,1e-5)); return mv+s*(th+px-hw)*(frac(uv.x*8.0)>.5?1.0:-1.0);',[('mv',(mv,'')),('uv',(uv,'')),('n',(E('VertexNormalWS'),'')),('t',(E('VertexTangentWS'),'')),('p',(E('WorldPosition'),'')),('c',(E('CameraPositionWS'),'')),('thick',S('WhiskThick',.8)),('tip',S('WhiskTip',.55)),('single',S('SingleThick',.0055))],3,'room for the soft edge of a whisker'))
        put(m,C('if(un>.97) return 0.0; float z=Parameters.ScreenPosition.w, f=saturate((z-8.0)/8.0); if(uv.x<1.0) return max(f*saturate(max(a-lo,0.0)*gain),mark); '+wk+'float x=abs(frac(uv.x*8.0)*2.0-1.0)*(th+px); return max(f*wo*saturate(min((th+.5*px-x)/px,2.0*th/px)),mark);',[('un',(un,'')),('uv',(uv,'')),('a',(t,'A')),('lo',S('FringeLo',.04)),('gain',S('FringeGain',1.6)),('mark',S('FringeMark',.0045)),('thick',S('WhiskThick',.8)),('tip',S('WhiskTip',.55)),('single',S('SingleThick',.0055)),('wo',S('WhiskOpacity',1.0))],1,'how much of a pixel a hair covers'),P.MP_OPACITY); done(m,'M_OzzyFringe')
        m,E,C,dz=mat('M_OzzySkinB',True); t=E('TextureSampleParameter2D',parameter_name='Color',texture=unreal.load_asset(D+'Ozzy/T_OzzyBody')); b=E('TextureSampleParameter2D',parameter_name='Bump',texture=unreal.load_asset(D+'Ozzy/T_OzzyFlat'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL); s=E('TwoSidedSign'); S=lambda n,v:(E('ScalarParameter',parameter_name=n,default_value=v),'')
        put(m,C('float l=dot(c,float3(.2126,.7152,.0722)); float skin=hue*smoothstep(.34,.44,(c.r-c.b)/max(c.r,.001))*smoothstep(.030,.048,l); return lerp(lerp(c,l*float3(1.06,1.0,.91),.8*(1.0-skin))*dark*lerp(float3(1,1,1),float3(.95,1.0,1.35),skin),c,smoothstep(.08,.25,l)*(1.0-skin));',[('c',(t,'RGB')),('hue',S('SkinHue',0.0)),('dark',S('DarkTint',.8))],3,'colour'),P.MP_BASE_COLOR); put(m,C('return n*float3(1,1,s);',[('n',(b,'RGB')),('s',(s,''))],3,'normal'),P.MP_NORMAL)
        put(m,C('return c*smoothstep(.08,.25,dot(c,float3(.2126,.7152,.0722)))*k;',[('c',(t,'RGB')),('k',S('Through',.3))],3,'light through white fur'),P.MP_SUBSURFACE_COLOR); put(m,S('Thick',.93)[0],P.MP_OPACITY)
        put(m,S('Shine',.06)[0],P.MP_SPECULAR); put(m,S('Rough',.7)[0],P.MP_ROUGHNESS); put(m,dz,P.MP_OPACITY_MASK); mv,_,un=pack(E,C,.35,.9)      # his skin casts the shadow for his whole coat, puffed out as thick as that is (hull.py)
        put_offset(shadow(E,mv,C('return mv+nw*Texture2DSampleLevel(T,TSampler,float2((P.x+60.0)/100.0,(P.z+4.0)/50.0),0).r*6.0*k*(1.0-un);',[('mv',(mv,'')),('nw',(E('VertexNormalWS'),'')),('P',(E('PreSkinnedPosition'),'')),('T',(E('TextureObject',texture=unreal.load_asset(D+'Ozzy/T_OzzyHull'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),'')),('k',S('Hull',.7)),('un',(un,''))],3,'as thick as his coat'))); done(m,'M_OzzySkinB')
    if not L.does_asset_exist(D+'Material/M_OzzyEyeB') or V.get('rebuild_eye'):
        m,E,C,dz=mat('M_OzzyEyeB'); uv=E('TextureCoordinate'); S=lambda n,v:(E('ScalarParameter',parameter_name=n,default_value=v),''); t=E('TextureSampleParameter2D',parameter_name='Color',texture=unreal.load_asset(D+'Ozzy/T_OzzyIris')); M.connect_material_expressions(C('return (uv-.5)*k+.5;',[('uv',(uv,'')),('k',S('IrisScale',.56))],2,'iris wide enough to fill the opening'),'',t,'UVs')
        put(m,C('''float k=saturate((log2(max(e,.0001))-lo)/max(hi-lo,.01)); float2 q=uv-.5; float w=lerp(w0,w1,k),h=lerp(h0,h1,k); float y=(q.y+up)/h, pk=lerp(-.25,-.08,k); float t=(y-pk)/(y<pk?1.0+pk:1.0-pk); float edge=w*pow(saturate(1.0-t*t),y<pk?lerp(.6,.5,k):lerp(1.0,.5,k))-.012*smoothstep(.9,1.1,abs(y)); float p=smoothstep(-.006,.008,abs(q.x)-edge); float lid=lerp(shade,1.0,smoothstep(-.34,-.12,q.y));
float3 P=Parameters.WorldPosition_CamRelative, px=ddx(P), py=ddy(P); float2 ux=ddx(uv), uy=ddy(uv); float det=ux.x*uy.y-ux.y*uy.x; det=abs(det)<1e-12?1e-12:det; float3 N=normalize(n+((px*uy.y-py*ux.y)*q.x+(py*ux.x-px*uy.x)*q.y)/det*.485), V=Parameters.CameraVector, R=2.0*dot(N,V)*N-V;
float a=abs(frac((degrees(atan2(R.y,R.x))+128.0)/180.0)*180.0-90.0); float win=smoothstep(11.0,8.0,a)*smoothstep(.20,.26,R.z)*smoothstep(.56,.50,R.z)*(1.0-.5*smoothstep(1.9,.9,a))+.09*smoothstep(52.0,14.0,a)*smoothstep(-.10,.30,R.z);
float3 lm=float3(.2126,.7152,.0722), I=clamp(Parameters.AbsoluteWorldPosition*View.VolumetricLightmapWorldToUVScale+View.VolumetricLightmapWorldToUVAdd,0.0,.99)*View.VolumetricLightmapIndirectionTextureSize; float4 B=View.VolumetricLightmapIndirectionTexture.Load(int4(I,0));
float3 A=Texture3DSampleLevel(View.VolumetricLightmapBrickAmbientVector,View.SharedBilinearClampedSampler,(B.xyz*(View.VolumetricLightmapBrickSize+1.0)+frac(I/max(B.w,1.0))*View.VolumetricLightmapBrickSize+.5)*View.VolumetricLightmapBrickTexelSize,0).rgb; float la=dot(A,lm);
float3 a3=la>1e-7?max(A/la,.02):float3(1,1,1); float2 gb=log2(a3.gb/a3.r); float3 g3=c*float3(1,clamp(exp2(-gb*float2(adapt,lerp(adapt,adaptb,smoothstep(-.5,.5,gb.y)))),float2(.8,.7),float2(1.25,1.7))); g3*=dot(c,lm)/max(dot(g3,lm),1e-5);
return g3*lerp(.012,1.0,p)*lid*bright+sky*smoothstep(-.05,.35,R.z)+window*win;''',[('c',(t,'RGB')),('uv',(uv,'')),('n',(E('VertexNormalWS'),'')),('sky',S('MirrorSky',.008)),('window',S('MirrorWindow',.17)),('e',(E('EyeAdaptation'),'')),('up',S('PupilUp',.04)),('lo',S('DilateFrom',-6.5)),('hi',S('DilateTo',-.5)),('w0',S('PupilW',.066)),('w1',S('PupilWDark',.15)),('h0',S('PupilH',.150)),('h1',S('PupilHDark',.21)),('shade',S('LidShade',.45)),('adapt',S('Adapt',.8)),('adaptb',S('AdaptBlue',.3)),('bright',S('Bright',.9))],3,'gold iris. His eyes mirror a faint sky and one small bright window on either side of the world (a large soft one made his pupils look milky): the ball is Stray\'s, flatter than a cornea (radius 1.66 cm, a cat\'s about .92), so its normals are bent outward for the mirror only; it is painted on, so it never shines brighter than the light on him. Pupil high in the eye, broad above and pointed below, widening as the game raises its exposure (about 2^-8 by a window, 2^0 in the dark); shade under the lid. His gold would turn yellow-green in blue rooms and orange in the sun, so most of the colour of the baked light is taken off the iris (Adapt; AdaptBlue for the blue of cold light), as a camera does in the photos; within limits, so that lamps of another colour do not make it odd'),P.MP_BASE_COLOR)
        put(m,S('Shine',.4)[0],P.MP_SPECULAR); put(m,S('Rough',.09)[0],P.MP_ROUGHNESS); put(m,dz,P.MP_OPACITY_MASK); done(m,'M_OzzyEyeB')
        m,E,C,dz=mat('M_OzzyNone'); put(m,E('Constant',r=0.0),P.MP_OPACITY_MASK); done(m,'M_OzzyNone')
    inst('MI_OzzyEye','M_OzzyEyeB',V['eye'],{'Color':'Ozzy/T_OzzyIris'})
    inst('MI_OzzyHair','M_OzzyHairB',V['hair']); inst('MI_OzzyFringe','M_OzzyFringe',V['fringe']); inst('MI_OzzyBody','M_OzzySkinB',V['body'],{'Color':'Ozzy/T_OzzyBody','Bump':'Ozzy/T_OzzyFlat'}); inst('MI_OzzyHead','M_OzzySkinB',V['head'],{'Color':'Ozzy/T_OzzyHead','Bump':'Ozzy/T_OzzyFlat'})
    log('MATS OK')
except Exception: log('FAIL',traceback.format_exc())
