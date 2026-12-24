import bpy, os, math
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=24;s.eevee.use_gtao=True
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100;s.render.fps=24;s.frame_end=120
s.world.use_nodes=True;nt=s.world.node_tree;bg=nt.nodes.get('Background');env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(os.path.abspath('city.hdr'));nt.links.new(env.outputs['Color'],bg.inputs[0]);bg.inputs[1].default_value=.65
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=8,location=(0,100,23));moon=bpy.context.object
m=bpy.data.materials.new('NASA lunar map');m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF');tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('moon.jpg'));nt.links.new(tex.outputs['Color'],p.inputs['Base Color']);nt.links.new(tex.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.8;p.inputs['Roughness'].default_value=1;moon.data.materials.append(m)
for f in moon.data.polygons:f.use_smooth=True
moon.scale=(.7,)*3;moon.keyframe_insert(data_path='scale',frame=1);moon.scale=(1.3,)*3;moon.keyframe_insert(data_path='scale',frame=120)
bpy.ops.object.camera_add(location=(0,0,1.65));cam=bpy.context.object;s.camera=cam;cam.data.lens=30
for f,target in [(1,(0,100,10)),(120,(0,100,23))]:
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert(data_path='rotation_euler',frame=f)
s.render.image_settings.file_format='PNG';s.render.filepath=os.path.abspath('frames/f_');os.makedirs('frames',exist_ok=True);bpy.ops.render.render(animation=True)
