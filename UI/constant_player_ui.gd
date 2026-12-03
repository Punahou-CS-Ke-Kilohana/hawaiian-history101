extends Control

@onready var quest_title: Label = $Title/Quest_Title
@onready var quest_description: Label = $Description/Quest_description
@onready var quest_completion: ColorRect = $Completion

var first_update := true

func _ready() -> void:
	quest_completion.hide()

	QuestManager.quest_updated.connect(update_quest)

	update_quest(QuestManager.current_quest)


func update_quest(quest: Dictionary) -> void:
	quest_title.text = quest["title"]
	quest_description.text = quest["description"]

	# Don't play the animation when the UI first loads
	if first_update:
		first_update = false
		return

	# Only show completion when the quest is completed
	if quest["active"]:
		return

	quest_completion.show()
	await get_tree().create_timer(0.5).timeout
	quest_completion.hide()
	await get_tree().create_timer(0.5).timeout
	quest_completion.show()
	await get_tree().create_timer(0.5).timeout
	quest_completion.hide()
