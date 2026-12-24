"""带骨骼、表情、动作的 GLB 转 FBX，并回读核对。用法：python tofbx.py <GLB 文件...>（需要 pip install bpy）"""
import bpy,sys,os
def stat():
    A=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    return dict(bones=len(A.data.bones),clips=len({a.name.split('|')[-1] for a in bpy.data.actions if not a.name.startswith('Key')}),mesh={o.name:(len(o.data.polygons),[round(x,2) for x in o.dimensions],len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0) for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Ico')})
def poses():
    """每个动作取三个时刻，记下所有骨骼的位置"""
    A=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; sc=bpy.context.scene; out={}; A.animation_data_create(); [setattr(t,'mute',True) for t in A.animation_data.nla_tracks]
    for a in bpy.data.actions:
        if a.name.startswith('Key') or a.name.startswith('Shape'): continue
        A.animation_data.action=a
        if hasattr(a,'slots') and len(a.slots): A.animation_data.action_slot=a.slots[0]
        f0,f1=a.frame_range; v=[]
        for u in(0,.37,.8):
            f=f0+(f1-f0)*u; sc.frame_set(int(f),subframe=f-int(f)); bpy.context.view_layer.update(); r=A.matrix_world@A.pose.bones['hips'].head; v+=[list((A.matrix_world@b.head)-r) for b in sorted(A.pose.bones,key=lambda b:b.name)]
        out[a.name.split('|')[-1]]=v
    return out
def posediff(p,q): return max((sum((x-y)**2 for x,y in zip(m,n))**.5,k) for k in p for m,n in zip(p[k],q[k]))
bad=0
for f in sys.argv[1:]:
    b=f[:-4]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=60; bpy.ops.import_scene.gltf(filepath=f,bone_heuristic='BLENDER')
    for o in list(bpy.data.objects):
        if o.name.startswith('Ico'): bpy.data.objects.remove(o)
    a=stat(); pa=poses() if a['clips'] else None; bpy.ops.export_scene.fbx(filepath=b+'.fbx',object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=a['clips']>0,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,path_mode='COPY',embed_textures=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=b+'.fbx'); c=stat(); pd=posediff(pa,poses()) if pa and a['clips']==c['clips'] else (0,'')
    ok=a['bones']==c['bones'] and a['clips']==c['clips'] and a['mesh'].keys()==c['mesh'].keys() and all(x[0]==y[0] and x[2]==y[2] and max(abs(p-q) for p,q in zip(x[1],y[1]))<.021 for x,y in((a['mesh'][k],c['mesh'][k]) for k in a['mesh']) if not a['clips']) and pd[0]<.01
    bad+=not ok; print('CHK',os.path.basename(b),'一致' if ok else f'不一致 {a} {c} {pd}',f'动作骨骼最大偏差 {pd[0]*1000:.1f} 毫米' if pa else '',f"{os.path.getsize(b+'.fbx')/1e6:.1f} MB",flush=True)
print('CHK 不一致',bad); sys.exit(bool(bad))
