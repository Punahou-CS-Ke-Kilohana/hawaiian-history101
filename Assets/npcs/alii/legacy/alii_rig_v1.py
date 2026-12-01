import bpy, os
from mathutils import Vector

OUT = r"G:\Hawaiian101\npcs\alii"
ob = bpy.data.objects["Alii"]

arm = bpy.data.armatures.new("Alii_Rig")
rig = bpy.data.objects.new("Alii_Rig", arm)
bpy.context.scene.collection.objects.link(rig)
arm.display_type = "STICK"
rig.show_in_front = True

B = [("Hips", (0, 0, .98), (0, 0, 1.07), None),
     ("Spine", (0, 0, 1.07), (0, 0, 1.19), "Hips"),
     ("Spine1", (0, 0, 1.19), (0, 0, 1.31), "Spine"),
     ("Spine2", (0, 0, 1.31), (0, 0, 1.50), "Spine1"),
     ("Neck", (0, 0, 1.50), (0, 0, 1.63), "Spine2"),
     ("Head", (0, 0, 1.63), (0, 0, 1.80), "Neck"),
     ("HeadTop_End", (0, 0, 1.80), (0, 0, 1.93), "Head")]
for s, side in ((1, "Left"), (-1, "Right")):
    B += [(side + "Shoulder", (s * .05, 0, 1.46), (s * .17, 0, 1.48), "Spine2"),
          (side + "Arm", (s * .17, 0, 1.48), (s * .46, 0, 1.49), side + "Shoulder"),
          (side + "ForeArm", (s * .46, 0, 1.49), (s * .71, 0, 1.49), side + "Arm"),
          (side + "Hand", (s * .71, 0, 1.49), (s * .86, 0, 1.486), side + "ForeArm"),
          (side + "UpLeg", (s * .11, 0, .97), (s * .11, -.005, .54), "Hips"),
          (side + "Leg", (s * .11, -.005, .54), (s * .11, 0, .09), side + "UpLeg"),
          (side + "Foot", (s * .11, 0, .09), (s * .11, -.12, .025), side + "Leg"),
          (side + "ToeBase", (s * .11, -.12, .025), (s * .11, -.19, .02), side + "Foot"),
          (side + "Toe_End", (s * .11, -.19, .02), (s * .11, -.23, .02), side + "ToeBase")]

win = bpy.context.window_manager.windows[0]
area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
region = next(r for r in area.regions if r.type == "WINDOW")
for o in bpy.context.view_layer.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
with bpy.context.temp_override(window=win, area=area, region=region, active_object=rig, object=rig):
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    for name, h, t, p in B:
        b = eb.new("mixamorig:" + name)
        b.head, b.tail, b.roll = Vector(h), Vector(t), 0.0
        if p:
            b.parent = eb["mixamorig:" + p]
            b.use_connect = (Vector(h) - eb["mixamorig:" + p].tail).length < 1e-6
    bpy.ops.object.mode_set(mode="OBJECT")

# check every vertex group has a matching bone
missing = [g.name for g in ob.vertex_groups if g.name not in arm.bones]
ob.parent = rig
mod = ob.modifiers.new("Armature", "ARMATURE")
mod.object = rig

# export GLB (rest pose, embedded texture, skin)
path = os.path.join(OUT, "alii.glb")
kw = dict(filepath=path, export_format="GLB", export_yup=True, export_skins=True,
          export_animations=False, export_texcoords=True, export_normals=True,
          export_materials="EXPORT", export_image_format="AUTO", use_selection=False)
try:
    bpy.ops.export_scene.gltf(**kw)
except TypeError as e:
    print("retry minimal export:", e)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "alii.blend"))
print("bones", len(arm.bones), "missing groups", missing, "glb bytes", os.path.getsize(path))
