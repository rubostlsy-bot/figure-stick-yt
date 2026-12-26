# Uji render satu gambar. Jalankan: python uji_blender.py
import bpy,time,os
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.mesh.primitive_uv_sphere_add()
m=bpy.data.materials.new("merah"); m.diffuse_color=(0.8,0.02,0.02,1)
m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(0.8,0.02,0.02,1)
bpy.context.object.data.materials.append(m)
c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("c",c); s.collection.objects.link(o); o.location=(0,-6,0); o.rotation_euler=(1.5708,0,0); s.camera=o
l=bpy.data.lights.new("l","SUN"); l.energy=3; lo=bpy.data.objects.new("l",l); s.collection.objects.link(lo); lo.rotation_euler=(0.8,0.3,0)
s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=16
s.render.resolution_x,s.render.resolution_y=720,1280
s.render.filepath=os.path.abspath("uji_blender.png")
t=time.time(); bpy.ops.render.render(write_still=True)
print("VERSI",bpy.app.version_string,"DETIK",round(time.time()-t,2))
