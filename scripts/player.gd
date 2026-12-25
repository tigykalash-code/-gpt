extends CharacterBody3D

@export var walk_speed: float = 4.2
@export var sprint_speed: float = 6.4
@export var mouse_sensitivity: float = 0.0022

var gravity: float = float(ProjectSettings.get_setting("physics/3d/default_gravity"))
var camera: Camera3D
var flashlight: SpotLight3D


func _ready() -> void:
	camera = $Camera3D
	flashlight = $Camera3D/SpotLight3D
	Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * mouse_sensitivity)
		camera.rotate_x(-event.relative.y * mouse_sensitivity)
		camera.rotation.x = clampf(camera.rotation.x, deg_to_rad(-82.0), deg_to_rad(82.0))

	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_F:
			flashlight.visible = not flashlight.visible


func _physics_process(delta: float) -> void:
	var direction := Vector3.ZERO
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
		direction -= global_transform.basis.z
	if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
		direction += global_transform.basis.z
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
		direction -= global_transform.basis.x
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
		direction += global_transform.basis.x

	direction.y = 0.0
	if direction.length_squared() > 1.0:
		direction = direction.normalized()

	if not is_on_floor():
		velocity.y -= gravity * delta
	else:
		velocity.y = 0.0

	var current_speed := sprint_speed if Input.is_key_pressed(KEY_SHIFT) else walk_speed
	velocity.x = direction.x * current_speed
	velocity.z = direction.z * current_speed
	move_and_slide()
