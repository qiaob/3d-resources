import bpy
for f in('LOD0','LOD1'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'out/mobile_{f}.glb')
    for m in bpy.data.materials:   # plain texture->BSDF links, so FBX keeps them
        t=m.node_tree; b=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not b: continue
        for n in t.nodes:
            if n.type=='TEX_IMAGE': t.links.new(n.outputs[0],b.inputs['Emission Color' if 'emissive' in n.image.name else 'Base Color'])
    bpy.ops.export_scene.fbx(filepath=f'out/mobile_{f}.fbx',path_mode='COPY',embed_textures=True,object_types={'MESH'},apply_scale_options='FBX_SCALE_UNITS',colors_type='LINEAR')
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'out/mobile_{f}.fbx')
    M=[o for o in bpy.data.objects if o.type=='MESH']
    print('CHECK',f,sum(len(o.data.polygons) for o in M),[(m.name,[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE']) for m in bpy.data.materials if m.node_tree],[(o.name,len(o.data.color_attributes),[round(x,1) for x in o.dimensions]) for o in M])
    if f=='LOD0': bpy.ops.export_scene.gltf(filepath='out/_rt.glb')
