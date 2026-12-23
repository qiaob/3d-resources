import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath='out/Lili.glb')
print([ (o.name,o.type) for o in bpy.data.objects]); print(len(bpy.data.actions),[a.name for a in bpy.data.actions])
for a in bpy.data.actions: a.use_fake_user=True
for o in list(bpy.data.objects):
    if o.type=='MESH' and not o.find_armature(): bpy.data.objects.remove(o)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=__import__('os').path.abspath('out/Lili.blend'),compress=True)
bpy.ops.export_scene.fbx(filepath='out/Lili.fbx',object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=True,bake_anim_simplify_factor=0,path_mode='COPY',embed_textures=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath='out/Lili.fbx')
print('FBX回读',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions],[(o.name,o.type,len(o.data.bones) if o.type=='ARMATURE' else 0) for o in bpy.data.objects],[i.name for i in bpy.data.images])
# 回读抽帧, 与 GLB 比对手部位置
import mathutils
def probe():
    ar=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; r={}
    for a in bpy.data.actions:
        n=a.name.split('|')[-1]
        ar.animation_data_create(); ar.animation_data.action=a
        if a.slots: ar.animation_data.action_slot=a.slots[0]
        fr=a.frame_range; bpy.context.scene.frame_set(int(fr[0]+round((fr[1]-fr[0])*.4)));
        r[n]=[(ar.matrix_world@ar.pose.bones[b].matrix).translation.copy() for b in('Hand_R','Prop_Spear','Prop_Cup','Head')]
    return r
A=probe(); bpy.ops.wm.open_mainfile(filepath=__import__('os').path.abspath('out/Lili.blend')); B=probe()
for k in B: print(k,[round((x-y).length,4) for x,y in zip(A[k],B[k])], k in A)
