extends Area3D

@export var quest_number: int = 1

var quest_completed := false


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node3D) -> void:
	if quest_completed:
		return

	if not body.is_in_group("player"):
		return

	# Check if the player has an active quest
	if not QuestManager.current_quest["active"]:
		return

	# Check if this is the correct quest
	if QuestManager.current_quest_number != quest_number:
		return

	complete_objective()


func complete_objective() -> void:
	quest_completed = true

	QuestManager.complete_quest()

	print("Quest completed!")
