"""the two maps his materials move his points by, where Stray's backpack covers him and how thick his coat is (hull.py), and a stand-in for Stray's own setting that says whether he wears it. packid.py gives the stand-in Stray's number afterwards, or the game would not recognise it"""
import os; OZ=os.environ['OZZY_HOME']
import unreal; L=unreal.EditorAssetLibrary; T=unreal.AssetToolsHelpers.get_asset_tools(); D='/Game/Character/Cat/'
p=D+'Fur/MC_CatFur'
if not L.does_asset_exist(p):
    m=T.create_asset('MC_CatFur',D+'Fur',unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew()); s=unreal.CollectionScalarParameter(); s.set_editor_property('parameter_name','FurBackpack'); s.set_editor_property('default_value',0.0); m.set_editor_property('scalar_parameters',[s]); unreal.log_warning('OZZY backpack setting %s'%L.save_asset(p,False))
for n,f in (('T_OzzyPack','build/tex/T_OzzyPack.png'),('T_OzzyHull','build/T_OzzyHull.png')):
    t=unreal.AssetImportTask(); t.filename=OZ+'/'+f; t.destination_path=D+'Ozzy'; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=False; T.import_asset_tasks([t]); a=unreal.load_asset(D+'Ozzy/'+n)
    for k,v in dict(compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,srgb=False,never_stream=True,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS).items(): a.set_editor_property(k,v)
    unreal.log_warning('OZZY map %s %s'%(n,L.save_asset(D+'Ozzy/'+n,False)))
