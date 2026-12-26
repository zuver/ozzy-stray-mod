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
        lum='float l=dot(c,float3(.2126,.7152,.0722)); float w=smoothstep(.08,.25,l); '
        put(m,C(lum+'float3 g=lerp(c,l.xxx,gray); return lerp(g*dark*float3(1.02,1.0,.92),c*white,w);',[('c',(t,'RGB')),('gray',S('Gray',.35)),('dark',S('DarkTint',.8)),('white',S('WhiteTint',.9))],3,'colour'),P.MP_BASE_COLOR)
        put(m,C(lum+'return c*w*k;',[('c',(t,'RGB')),('k',S('Through',.3))],3,'light through white fur'),P.MP_SUBSURFACE_COLOR); put(m,S('Thick',.93)[0],P.MP_OPACITY)
        put(m,C(lum+'return lerp(lerp(a,b,saturate(l*32.0)),d,w);',[('c',(t,'RGB')),('a',S('ShineGap',.02)),('b',S('ShineStrand',.16)),('d',S('ShineWhite',.2))],1,'shine only on the lighter strands'),P.MP_SPECULAR)
        put(m,C('return r;',[('r',S('Rough',.58))],1,'roughness'),P.MP_ROUGHNESS)
        put(m,C('float u=frac(uv.x*8.0)*2.0-1.0; return normalize(float3(u*k,0,1))*float3(1,1,s);',[('uv',(uv,'')),('s',(s,'')),('k',S('Round',.22))],3,'slightly round locks'),P.MP_NORMAL)
        f=unreal.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA'); dh=E('MaterialFunctionCall'); dh.set_material_function(f); soft=C(lum+'return saturate((a-lo)/max(lerp(hi,hiw,w)-lo,.01));',[('c',(t,'RGB')),('hiw',S('SoftHiWhite',.42)),('a',(t,'A')),('lo',S('SoftLo',.10)),('hi',S('SoftHi',.62))],1,'soft hair edges'); assert M.connect_material_expressions(soft,'',dh,'Alpha Threshold') or M.connect_material_expressions(soft,'',dh,'')
        put(m,C('return min(a,d);',[('a',(dh,'')),('d',(dz,''))],1,'mask'),P.MP_OPACITY_MASK); done(m,'M_OzzyHairB')
        m,E,C,dz=mat('M_OzzySkinB',True); t=E('TextureSampleParameter2D',parameter_name='Color',texture=unreal.load_asset(D+'Ozzy/T_OzzyBody')); b=E('TextureSampleParameter2D',parameter_name='Bump',texture=unreal.load_asset(D+'Ozzy/T_OzzyFlat'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL); s=E('TwoSidedSign'); S=lambda n,v:(E('ScalarParameter',parameter_name=n,default_value=v),'')
        put(m,C('float l=dot(c,float3(.2126,.7152,.0722)); return lerp(lerp(c,l*float3(1.03,1.0,.93),.8)*dark,c,smoothstep(.08,.25,l));',[('c',(t,'RGB')),('dark',S('DarkTint',.8))],3,'colour'),P.MP_BASE_COLOR); put(m,C('return n*float3(1,1,s);',[('n',(b,'RGB')),('s',(s,''))],3,'normal'),P.MP_NORMAL)
        put(m,C('return c*smoothstep(.08,.25,dot(c,float3(.2126,.7152,.0722)))*k;',[('c',(t,'RGB')),('k',S('Through',.3))],3,'light through white fur'),P.MP_SUBSURFACE_COLOR); put(m,S('Thick',.93)[0],P.MP_OPACITY)
        put(m,S('Shine',.06)[0],P.MP_SPECULAR); put(m,S('Rough',.7)[0],P.MP_ROUGHNESS); put(m,dz,P.MP_OPACITY_MASK); done(m,'M_OzzySkinB')
    if not L.does_asset_exist(D+'Material/M_OzzyEyeB') or V.get('rebuild_eye'):
        m,E,C,dz=mat('M_OzzyEyeB'); uv=E('TextureCoordinate'); S=lambda n,v:(E('ScalarParameter',parameter_name=n,default_value=v),''); t=E('TextureSampleParameter2D',parameter_name='Color',texture=unreal.load_asset(D+'Ozzy/T_OzzyIris')); M.connect_material_expressions(C('return (uv-.5)*k+.5;',[('uv',(uv,'')),('k',S('IrisScale',.56))],2,'iris wide enough to fill the opening'),'',t,'UVs')
        put(m,C('''float k=saturate((log2(max(e,.0001))-lo)/max(hi-lo,.01)); float2 q=uv-.5; float w=lerp(w0,w1,k),h=lerp(h0,h1,k); float y=(q.y+up)/h, pk=lerp(-.25,-.08,k); float t=(y-pk)/(y<pk?1.0+pk:1.0-pk); float edge=w*pow(saturate(1.0-t*t),y<pk?lerp(.6,.5,k):lerp(1.0,.5,k))-.012*smoothstep(.9,1.1,abs(y)); float p=smoothstep(-.006,.008,abs(q.x)-edge); float lid=lerp(shade,1.0,smoothstep(-.34,-.12,q.y)); return c*lerp(.012,1.0,p)*lid*bright;''',[('c',(t,'RGB')),('uv',(uv,'')),('e',(E('EyeAdaptation'),'')),('up',S('PupilUp',.04)),('lo',S('DilateFrom',-6.5)),('hi',S('DilateTo',-.5)),('w0',S('PupilW',.066)),('w1',S('PupilWDark',.15)),('h0',S('PupilH',.150)),('h1',S('PupilHDark',.21)),('shade',S('LidShade',.45)),('bright',S('Bright',.9))],3,'gold iris; pupil high in the eye, broad above and pointed below, widening as the game raises its exposure (about 2^-8 by a window, 2^0 in the dark); shade under the lid'),P.MP_BASE_COLOR)
        put(m,S('Shine',.4)[0],P.MP_SPECULAR); put(m,S('Rough',.09)[0],P.MP_ROUGHNESS); put(m,dz,P.MP_OPACITY_MASK); done(m,'M_OzzyEyeB')
        m,E,C,dz=mat('M_OzzyNone'); put(m,E('Constant',r=0.0),P.MP_OPACITY_MASK); done(m,'M_OzzyNone')
    inst('MI_OzzyEye','M_OzzyEyeB',V['eye'],{'Color':'Ozzy/T_OzzyIris'})
    inst('MI_OzzyHair','M_OzzyHairB',V['hair']); inst('MI_OzzyBody','M_OzzySkinB',V['body'],{'Color':'Ozzy/T_OzzyBody','Bump':'Ozzy/T_OzzyFlat'}); inst('MI_OzzyHead','M_OzzySkinB',V['head'],{'Color':'Ozzy/T_OzzyHead','Bump':'Ozzy/T_OzzyFlat'})
    log('MATS OK')
except Exception: log('FAIL',traceback.format_exc())
