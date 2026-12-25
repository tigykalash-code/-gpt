extends Node3D

const PlayerScript = preload("res://scripts/player.gd")
const MonsterScript = preload("res://scripts/monster.gd")

var player: CharacterBody3D
var monster: CharacterBody3D
var note_label: Label
var message_label: Label
var overlay: ColorRect
var overlay_label: Label

var notes_collected: int = 0
var message_time: float = 0.0
var is_paused: bool = false
var game_over: bool = false


func _ready() -> void:
	_build_environment()
	_build_level()
	_spawn_player()
	_spawn_monster()
	_spawn_notes()
	_spawn_exit()
	_build_hud()
	_show_message("Найди три записки и доберись до выхода.\nWASD — движение · Shift — бег · F — фонарь · Esc — пауза", 8.0)


func _process(delta: float) -> void:
	if message_time > 0.0:
		message_time -= delta
		if message_time <= 0.0 and message_label != null:
			message_label.text = ""


func _unhandled_input(event: InputEvent) -> void:
	if game_over:
		return

	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
		_toggle_pause()
		get_viewport().set_input_as_handled()
		return

	if is_paused and event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		_toggle_pause()


func _build_environment() -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.008, 0.012, 0.022)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.34, 0.39, 0.48)
	env.ambient_light_energy = 0.42
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_light_color = Color(0.035, 0.045, 0.07)
	env.fog_density = 0.018
	world.environment = env
	add_child(world)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-58.0, 28.0, 0.0)
	sun.light_energy = 0.18
	sun.shadow_enabled = true
	add_child(sun)


func _build_level() -> void:
	var floor_material := _make_material(Color(0.105, 0.12, 0.14))
	var wall_material := _make_material(Color(0.16, 0.18, 0.21))
	var trim_material := _make_material(Color(0.055, 0.065, 0.08))

	_add_box_body("Floor", Vector3(0, -0.5, 0), Vector3(44, 1, 44), floor_material)

	# Perimeter of the playable area.
	_add_box_body("NorthWall", Vector3(0, 2, -22), Vector3(44, 4, 1), wall_material)
	_add_box_body("SouthWall", Vector3(0, 2, 22), Vector3(44, 4, 1), wall_material)
	_add_box_body("WestWall", Vector3(-22, 2, 0), Vector3(1, 4, 44), wall_material)
	_add_box_body("EastWall", Vector3(22, 2, 0), Vector3(1, 4, 44), wall_material)

	# Interior partitions make a simple, navigable maze.
	_add_box_body("PartitionA", Vector3(-13, 2, -3), Vector3(1, 4, 25), wall_material)
	_add_box_body("PartitionB", Vector3(-4, 2, 9), Vector3(17, 4, 1), wall_material)
	_add_box_body("PartitionC", Vector3(5, 2, -6), Vector3(1, 4, 24), wall_material)
	_add_box_body("PartitionD", Vector3(14, 2, 7), Vector3(15, 4, 1), wall_material)
	_add_box_body("PartitionE", Vector3(-17, 2, -14), Vector3(10, 4, 1), wall_material)

	# Low blocks add visual cover and make the hallways less empty.
	_add_box_body("StorageBlock1", Vector3(-8, 0.8, 15), Vector3(3, 1.6, 2), trim_material)
	_add_box_body("StorageBlock2", Vector3(9, 0.8, -15), Vector3(3, 1.6, 2), trim_material)

	_add_lamp(Vector3(-17, 3.2, 14))
	_add_lamp(Vector3(2, 3.2, 14))
	_add_lamp(Vector3(17, 3.2, -7))


func _add_lamp(at: Vector3) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = at
	lamp.light_color = Color(0.55, 0.67, 0.85)
	lamp.light_energy = 0.75
	lamp.omni_range = 8.0
	lamp.shadow_enabled = false
	add_child(lamp)


func _add_box_body(node_name: String, at: Vector3, dimensions: Vector3, material: Material) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = node_name
	body.position = at

	var mesh_instance := MeshInstance3D.new()
	var box_mesh := BoxMesh.new()
	box_mesh.size = dimensions
	mesh_instance.mesh = box_mesh
	mesh_instance.material_override = material
	body.add_child(mesh_instance)

	var collision := CollisionShape3D.new()
	var box_shape := BoxShape3D.new()
	box_shape.size = dimensions
	collision.shape = box_shape
	body.add_child(collision)

	add_child(body)
	return body


func _make_material(color: Color, emission: Color = Color.BLACK, emission_strength: float = 0.0) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.94
	if emission_strength > 0.0:
		material.emission_enabled = true
		material.emission = emission
		material.emission_energy_multiplier = emission_strength
	return material


func _spawn_player() -> void:
	player = CharacterBody3D.new()
	player.name = "Player"
	player.set_script(PlayerScript)
	player.position = Vector3(0, 0.95, 17)

	var body_shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.34
	capsule.height = 1.9
	body_shape.shape = capsule
	player.add_child(body_shape)

	var camera := Camera3D.new()
	camera.name = "Camera3D"
	camera.position = Vector3(0, 0.55, 0)
	camera.current = true
	camera.fov = 82.0
	player.add_child(camera)

	var flashlight := SpotLight3D.new()
	flashlight.name = "SpotLight3D"
	flashlight.position = Vector3(0, 0, -0.18)
	flashlight.light_color = Color(0.82, 0.9, 1.0)
	flashlight.light_energy = 5.0
	flashlight.spot_range = 24.0
	flashlight.spot_angle = 34.0
	flashlight.shadow_enabled = true
	camera.add_child(flashlight)

	add_child(player)


func _spawn_monster() -> void:
	monster = CharacterBody3D.new()
	monster.name = "TheWatcher"
	monster.set_script(MonsterScript)
	monster.position = Vector3(17, 0.95, -14)
	monster.collision_layer = 0
	monster.collision_mask = 0

	var body_shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.43
	capsule.height = 1.95
	body_shape.shape = capsule
	monster.add_child(body_shape)

	var dark_material := _make_material(Color(0.012, 0.016, 0.024))
	var body_mesh := MeshInstance3D.new()
	var capsule_mesh := CapsuleMesh.new()
	capsule_mesh.radius = 0.43
	capsule_mesh.height = 1.95
	body_mesh.mesh = capsule_mesh
	body_mesh.material_override = dark_material
	monster.add_child(body_mesh)

	var eye_material := _make_material(Color(0.8, 0.025, 0.018), Color(1.0, 0.015, 0.008), 3.0)
	for x_offset in [-0.15, 0.15]:
		var eye := MeshInstance3D.new()
		var eye_mesh := SphereMesh.new()
		eye_mesh.radius = 0.065
		eye_mesh.height = 0.13
		eye.mesh = eye_mesh
		eye.material_override = eye_material
		eye.position = Vector3(x_offset, 0.36, -0.36)
		monster.add_child(eye)

	monster.set("target", player)
	monster.connect("caught", Callable(self, "_on_monster_caught"))
	add_child(monster)


func _spawn_notes() -> void:
	_add_note(Vector3(16, 0.15, 14), 1)
	_add_note(Vector3(-17, 0.15, -8), 2)
	_add_note(Vector3(11, 0.15, -16), 3)


func _add_note(at: Vector3, note_number: int) -> void:
	var area := Area3D.new()
	area.name = "Note%d" % note_number
	area.position = at
	area.collision_layer = 2
	area.collision_mask = 1

	var trigger := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 1.25
	trigger.shape = sphere
	area.add_child(trigger)

	var paper := MeshInstance3D.new()
	var paper_mesh := BoxMesh.new()
	paper_mesh.size = Vector3(0.85, 0.055, 0.55)
	paper.mesh = paper_mesh
	paper.material_override = _make_material(Color(0.78, 0.72, 0.53), Color(0.5, 0.35, 0.12), 0.4)
	paper.position.y = 0.28
	paper.rotation_degrees.x = -12.0
	area.add_child(paper)

	var marker := Label3D.new()
	marker.text = "ЗАПИСКА %02d" % note_number
	marker.position.y = 0.8
	marker.font_size = 28
	marker.modulate = Color(0.95, 0.82, 0.55)
	marker.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	area.add_child(marker)

	area.body_entered.connect(_on_note_body_entered.bind(area, note_number))
	add_child(area)


func _on_note_body_entered(body: Node3D, area: Area3D, note_number: int) -> void:
	if body != player or game_over:
		return
	area.queue_free()
	notes_collected += 1
	_show_message("Ты нашёл записку %d из 3. Здесь кто-то был до тебя..." % note_number, 4.0)
	_update_note_counter()


func _spawn_exit() -> void:
	var exit_position := Vector3(18, 0.0, -18)
	var gate_material := _make_material(Color(0.12, 0.22, 0.18), Color(0.08, 0.8, 0.35), 1.5)

	_add_box_body("ExitLeftPost", exit_position + Vector3(-1.25, 1.6, 0), Vector3(0.25, 3.2, 0.35), gate_material)
	_add_box_body("ExitRightPost", exit_position + Vector3(1.25, 1.6, 0), Vector3(0.25, 3.2, 0.35), gate_material)
	_add_box_body("ExitTop", exit_position + Vector3(0, 3.05, 0), Vector3(2.7, 0.25, 0.35), gate_material)

	var area := Area3D.new()
	area.name = "ExitTrigger"
	area.position = exit_position
	area.collision_layer = 2
	area.collision_mask = 1
	var trigger := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(2.6, 2.5, 2.0)
	trigger.shape = shape
	area.add_child(trigger)
	area.body_entered.connect(_on_exit_body_entered)
	add_child(area)


func _on_exit_body_entered(body: Node3D) -> void:
	if body != player or game_over:
		return
	if notes_collected < 3:
		_show_message("Выход заперт. Нужно найти все три записки.", 3.0)
		return
	_finish_game(true)


func _on_monster_caught() -> void:
	if not game_over:
		_finish_game(false)


func _finish_game(escaped: bool) -> void:
	game_over = true
	player.set_physics_process(false)
	monster.set_physics_process(false)
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	overlay.visible = true
	if escaped:
		overlay_label.text = "ТЫ ВЫБРАЛСЯ\n\nВсе записки собраны. Спасибо за игру!\n\nЗакрой окно, чтобы выйти."
	else:
		overlay_label.text = "ОН ТЕБЯ НАШЁЛ\n\nПопробуй ещё раз: собирай записки и не стой на месте.\n\nЗакрой окно, чтобы выйти."


func _build_hud() -> void:
	var canvas := CanvasLayer.new()
	canvas.name = "HUD"
	add_child(canvas)

	note_label = Label.new()
	note_label.position = Vector2(24, 18)
	note_label.size = Vector2(320, 42)
	note_label.add_theme_font_size_override("font_size", 26)
	note_label.add_theme_color_override("font_color", Color(0.92, 0.94, 1.0))
	note_label.add_theme_color_override("font_shadow_color", Color.BLACK)
	note_label.add_theme_constant_override("shadow_offset_x", 2)
	note_label.add_theme_constant_override("shadow_offset_y", 2)
	canvas.add_child(note_label)
	_update_note_counter()

	message_label = Label.new()
	message_label.position = Vector2(24, 64)
	message_label.size = Vector2(900, 92)
	message_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	message_label.add_theme_font_size_override("font_size", 18)
	message_label.add_theme_color_override("font_color", Color(0.9, 0.92, 1.0))
	message_label.add_theme_color_override("font_shadow_color", Color.BLACK)
	message_label.add_theme_constant_override("shadow_offset_x", 2)
	message_label.add_theme_constant_override("shadow_offset_y", 2)
	canvas.add_child(message_label)

	overlay = ColorRect.new()
	overlay.name = "Overlay"
	overlay.color = Color(0.005, 0.008, 0.015, 0.86)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay.visible = false
	overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	canvas.add_child(overlay)

	overlay_label = Label.new()
	overlay_label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay_label.offset_left = 40
	overlay_label.offset_top = 40
	overlay_label.offset_right = -40
	overlay_label.offset_bottom = -40
	overlay_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	overlay_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	overlay_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	overlay_label.add_theme_font_size_override("font_size", 30)
	overlay_label.add_theme_color_override("font_color", Color(0.92, 0.94, 1.0))
	overlay.add_child(overlay_label)


func _update_note_counter() -> void:
	if note_label != null:
		note_label.text = "ЗАПИСКИ: %d / 3" % notes_collected


func _show_message(text: String, seconds: float = 3.0) -> void:
	if message_label == null:
		return
	message_label.text = text
	message_time = seconds


func _toggle_pause() -> void:
	if game_over:
		return

	is_paused = not is_paused
	player.set_physics_process(not is_paused)
	monster.set_physics_process(not is_paused)

	if is_paused:
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		overlay_label.text = "ПАУЗА\n\nEsc — продолжить\nWASD — движение · Shift — бег · F — фонарь"
		overlay.visible = true
	else:
		overlay.visible = false
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
