
extends Node

const LOADING_SCREEN = preload("res://Loading_Screen.tscn")

var loading_screen: CanvasLayer
var is_loading: bool = false


func _ready() -> void:
	print("SCENELOADER IS RUNNING")

	loading_screen = LOADING_SCREEN.instantiate()
	loading_screen.layer = 100

	get_tree().root.add_child.call_deferred(loading_screen)

	await get_tree().process_frame

	loading_screen.visible = false

	print("LOADING SCREEN READY")
	print("IS IN TREE: ", loading_screen.is_inside_tree())
