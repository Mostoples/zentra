# Simpan model jam apa adanya ke .blend supaya bisa dipakai film: blender -b --factory-startup -P tools/film_aset.py -- x
import bpy,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));exec(compile(open(R+'/tools/watch.py',encoding='utf8').read(),R+'/tools/watch.py','exec'))
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'):bpy.data.objects.remove(o)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=R+'/assets-src/film/jam.blend');print('SELESAI')
print('VT',[i.identifier for i in S.view_settings.bl_rna.properties['view_transform'].enum_items] or '',[x.identifier for x in S.render.bl_rna.properties['engine'].enum_items]);
for v in('ACES 2.0','ACES 1.3','Filmic','AgX'):
    try:S.view_settings.view_transform=v;print('ada',v)
    except Exception as e:print('tidak',v,str(e)[-160:])
print(hasattr(S,'compositing_node_group'),[a for a in dir(S.eevee) if not a.startswith('_')])
