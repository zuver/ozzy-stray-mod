import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import unreal
D='/Game/Character/Cat/Ozzy'; TC=unreal.TextureCompressionSettings; ns={'T_OzzyIris':1,'T_OzzyBody':1,'T_OzzyHead':1,'T_OzzyFur':1,'T_OzzyFurGrowth':0,'T_OzzyFlat':2}; ts=[]
for n in ns:
    t=unreal.AssetImportTask(); t.filename=OZ+'/build/tex/'+n+'.png'; t.destination_path=D; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=False; ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
for n,k in ns.items():
    a=unreal.load_asset(D+'/'+n); a.set_editor_property('compression_settings',TC.TC_NORMALMAP if k==2 else TC.TC_DEFAULT); a.set_editor_property('srgb',k==1); a.set_editor_property('never_stream',True); a.set_editor_property('compression_no_alpha',True); unreal.log_warning('OZZY %s %s'%(n,unreal.EditorAssetLibrary.save_asset(D+'/'+n,False)))

t=unreal.AssetImportTask(); t.filename=OZ+'/build/tex/T_OzzyHair.png'; t.destination_path=D; t.destination_name='T_OzzyHair'; t.automated=True; t.replace_existing=True; t.save=False; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
a=unreal.load_asset(D+'/T_OzzyHair'); a.set_editor_property('compression_settings',TC.TC_DEFAULT); a.set_editor_property('srgb',True); a.set_editor_property('never_stream',True); a.set_editor_property('compression_no_alpha',False)
try: a.set_editor_property('alpha_coverage_thresholds',unreal.Vector4(0,0,0,.33)); unreal.log_warning('OZZY coverage set')
except Exception as e: unreal.log_warning('OZZY coverage FAILED %s'%e)
unreal.log_warning('OZZY T_OzzyHair %s'%unreal.EditorAssetLibrary.save_asset(D+'/T_OzzyHair',False))
