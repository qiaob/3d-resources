"""GLB 转 FBX 并回读核对尺寸。用法：python tofbx.py <GLB 文件...>（需要 pip install bpy）"""
import bpy,sys,os
bad=0
for f in sys.argv[1:]:
    b=f[:-4]; D=lambda:{o.name:list(o.dimensions)+[len(o.data.polygons)] for o in bpy.data.objects if o.type=='MESH'}
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); A=D()
    bpy.ops.export_scene.fbx(filepath=b+'.fbx',object_types={'MESH'},bake_anim=False,path_mode='COPY',embed_textures=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=b+'.fbx'); B=D()
    ok=A.keys()==B.keys() and all(abs(x-y)<=1e-3*max(abs(x),1e-3)+1e-5 for k in A for x,y in zip(A[k],B[k])) and (len(bpy.data.images)>=1 or b.endswith('_Collision')); bad+=not ok; print('CHK',os.path.basename(b),'一致' if ok else f'不一致 {A} {B}')
print('CHK 不一致',bad); sys.exit(bool(bad))
