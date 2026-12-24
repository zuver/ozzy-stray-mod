import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import unreal
D='/Game/Character/Cat/Texture/export'; TC=unreal.TextureCompressionSettings; ns={'Cat_Eye_iris':1,'CAT_Body_D':1,'CAT_Head_D':1,'Cat_furmesh_CO':1,'CAT_Body_LP':0,'CAT_Head_LP':0,'Cat_furmesh_FurGrowth':0,'CAT_Body_NM':2,'CAT_Head_NM':2}; ts=[]
for n in ns:
    t=unreal.AssetImportTask(); t.filename=OZ+'/build/tex/'+n+'.png'; t.destination_path=D; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=False; ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
for n,k in ns.items():
    a=unreal.load_asset(D+'/'+n); a.set_editor_property('compression_settings',TC.TC_NORMALMAP if k==2 else TC.TC_DEFAULT); a.set_editor_property('srgb',k==1); a.set_editor_property('never_stream',True); a.set_editor_property('compression_no_alpha',True); unreal.log_warning('OZZY %s %s'%(n,unreal.EditorAssetLibrary.save_asset(D+'/'+n,False)))

D2='/Game/Character/Cat/Texture'; t=unreal.AssetImportTask(); t.filename=OZ+'/build/tex/Moustache_D.png'; t.destination_path=D2; t.destination_name='Moustache_D'; t.automated=True; t.replace_existing=True; t.save=False; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
a=unreal.load_asset(D2+'/Moustache_D'); a.set_editor_property('compression_settings',TC.TC_DEFAULT); a.set_editor_property('srgb',True); a.set_editor_property('never_stream',True); a.set_editor_property('compression_no_alpha',False)
try: a.set_editor_property('alpha_coverage_thresholds',unreal.Vector4(0,0,0,.33)); unreal.log_warning('OZZY coverage set')
except Exception as e: unreal.log_warning('OZZY coverage FAILED %s'%e)
unreal.log_warning('OZZY Moustache_D %s'%unreal.EditorAssetLibrary.save_asset(D2+'/Moustache_D',False))
