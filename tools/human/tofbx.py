"""带骨骼、表情、动作的 GLB 转 FBX，并回读核对。用法：python tofbx.py <GLB 文件...>（需要 pip install bpy）"""
import bpy,sys,os
def stat():
    A=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    return dict(bones=len(A.data.bones),clips=len({a.name.split('|')[-1] for a in bpy.data.actions if not a.name.startswith('Key')}),mesh={o.name:(len(o.data.polygons),[round(x,2) for x in o.dimensions],len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0) for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Ico')})
bad=0
for f in sys.argv[1:]:
    b=f[:-4]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=60; bpy.ops.import_scene.gltf(filepath=f,bone_heuristic='BLENDER')
    for o in list(bpy.data.objects):
        if o.name.startswith('Ico'): bpy.data.objects.remove(o)
    a=stat(); bpy.ops.export_scene.fbx(filepath=b+'.fbx',object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=a['clips']>0,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,path_mode='COPY',embed_textures=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=b+'.fbx'); c=stat()
    ok=a['bones']==c['bones'] and a['clips']==c['clips'] and a['mesh'].keys()==c['mesh'].keys() and all(x[0]==y[0] and x[2]==y[2] and max(abs(p-q) for p,q in zip(x[1],y[1]))<.021 for x,y in((a['mesh'][k],c['mesh'][k]) for k in a['mesh']) if x[2] or 1)
    bad+=not ok; print('CHK',os.path.basename(b),'一致' if ok else f'不一致 {a} {c}',f"{os.path.getsize(b+'.fbx')/1e6:.1f} MB",flush=True)
print('CHK 不一致',bad); sys.exit(bool(bad))
