@tool
extends EditorScenePostImport
# Runs after every NPC GLB import. Godot ignores the glTF KHR_materials_specular extension,
# so materials arrive with specular 0.5 (shiny). The PS1 look wants matte surfaces.

func _post_import(scene: Node) -> Object:
	_fix(scene)
	return scene

func _fix(n: Node) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			if m is BaseMaterial3D:
				(m as BaseMaterial3D).metallic_specular = 0.0
				(m as BaseMaterial3D).roughness = 1.0
	for c in n.get_children():
		_fix(c)
