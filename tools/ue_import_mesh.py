import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import unreal,traceback
R=OZ+'/build/'; D='/Game/Character/Cat/'; L=unreal.EditorAssetLibrary; T=unreal.AssetToolsHelpers.get_asset_tools(); log=lambda *a: unreal.log_warning('OZZY '+' '.join(map(str,a)))
def fbx(name,skel,phys):
    o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=True; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.import_animations=False; o.import_materials=False; o.import_textures=False; o.create_physics_asset=phys; o.automated_import_should_detect_type=False
    if skel: o.skeleton=skel
    d=o.skeletal_mesh_import_data; d.set_editor_property('normal_import_method',unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS); d.set_editor_property('import_morph_targets',False); d.set_editor_property('use_t0_as_ref_pose',False); d.set_editor_property('convert_scene',True); d.set_editor_property('force_front_x_axis',False)
    t=unreal.AssetImportTask(); t.filename=R+name+'.fbx'; t.destination_path=D+'Mesh'; t.destination_name=name; t.automated=True; t.replace_existing=True; t.save=False; t.options=o; T.import_asset_tasks([t]); log(name,list(t.imported_object_paths)); return unreal.load_asset(D+'Mesh/'+name)
try:
    for p in ('Mesh/SKM_Cat','Mesh/Cat_Furmesh','Mesh/PA_Cat','Mesh/PA_Shadow_Cat','Mesh/SKL_Cat'):
        if L.does_asset_exist(D+p): L.delete_asset(D+p)
    m=fbx('SKM_Cat',None,True); sk=m.skeleton; pa=m.physics_asset; log('skeleton',sk.get_path_name(),'phys',pa and pa.get_path_name())
    L.rename_asset(sk.get_path_name().split('.')[0],D+'Mesh/SKL_Cat')
    if pa: L.rename_asset(pa.get_path_name().split('.')[0],D+'Mesh/PA_Cat'); L.duplicate_asset(D+'Mesh/PA_Cat',D+'Mesh/PA_Shadow_Cat'); m.set_editor_property('physics_asset',unreal.load_asset(D+'Mesh/PA_Cat')); m.set_editor_property('shadow_physics_asset',unreal.load_asset(D+'Mesh/PA_Shadow_Cat'))
    MI={'CAT_Body':'Material/MI_OzzyBody','CAT_Head':'Material/MI_OzzyHead','EYE':'Material/MI_OzzyEye','EYE_Trans':'Material/MI_OzzyFringe','CAT_Mustache':'Material/MI_OzzyHair'}
    def mic(p):
        if not L.does_asset_exist(D+p): a,b=(D+p).rsplit('/',1); T.create_asset(b,a,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
        return unreal.load_asset(D+p)
    # the lighter versions come before the materials are given out: the engine matches them by the names from the file
    n=0
    while os.path.exists(R+f'SKM_Cat_LOD{n+1}.fbx'): n+=1; log('lighter version',n,unreal.EditorSkeletalMeshLibrary.import_lod(m,n,R+f'SKM_Cat_LOD{n}.fbx'))
    k=unreal.EditorSkeletalMeshLibrary; log('points',[k.get_num_verts(m,i) for i in range(k.get_lod_count(m))])
    ms=list(m.materials); log('slots',[str(x.material_slot_name) for x in ms]); new=[]
    for x in ms: n=str(x.material_slot_name); y=unreal.SkeletalMaterial(); y.set_editor_property('material_interface',mic(MI[n])); y.set_editor_property('material_slot_name',n); new.append(y)
    m.set_editor_property('materials',new)
    k=unreal.EditorSkeletalMeshLibrary; assert len(m.materials)==len(MI),'he has %d material slots, not %d'%(len(m.materials),len(MI)); log('lods',k.get_lod_count(m),'materials',[x.material_interface.get_name() for x in m.materials])
    f=fbx('Cat_Furmesh',unreal.load_asset(D+'Mesh/SKL_Cat'),False); log('fur skeleton',f.skeleton.get_path_name(),'slots',[str(x.material_slot_name) for x in f.materials])
    for a in L.list_assets(D,True): L.save_asset(a.split('.')[0],False)
    log('assets',[a.split('.')[0].replace(D,'') for a in L.list_assets(D,True)]); log('OK')
except Exception: log('FAIL',traceback.format_exc())
