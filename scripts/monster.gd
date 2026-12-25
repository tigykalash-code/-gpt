extends CharacterBody3D

signal caught

@export var move_speed: float = 2.5
@export var notice_distance: float = 25.0
@export var catch_distance: float = 1.35

var target: Node3D


func _physics_process(_delta: float) -> void:
	if target == null:
		return

	var distance := global_position.distance_to(target.global_position)
	if distance > notice_distance:
		return

	var target_flat := Vector3(target.global_position.x, global_position.y, target.global_position.z)
	var direction := target_flat - global_position
	if direction.length_squared() < 0.001:
		return

	direction = direction.normalized()
	look_at(target_flat, Vector3.UP)
	velocity.x = direction.x * move_speed
	velocity.z = direction.z * move_speed
	velocity.y = 0.0
	move_and_slide()

	if distance <= catch_distance:
		set_physics_process(false)
		caught.emit()
