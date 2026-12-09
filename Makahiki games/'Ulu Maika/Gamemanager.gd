extends Node3D ## two towers 

var points = 0

func _on_middle_body_entered(body: Node3D) -> void:
	if body.is_in_group("scoring_objects"):
		points += 1

		var player = get_tree().get_first_node_in_group("Player")

		if player != null: ## needs to be from the player. cant let it just roll in or something by itself
			player.gamescore.add_points(1)

		print("Total points: ", points) ## add points 
