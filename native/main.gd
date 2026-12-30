extends Node
# Stand-in until the game is wired up: proves that the exported program runs.


func _ready() -> void:
	print("Night Shift ", ProjectSettings.get_setting("application/config/version"), " on ", RenderingServer.get_video_adapter_name())
	if "--check" in OS.get_cmdline_user_args():
		await get_tree().create_timer(1.0).timeout
		get_tree().quit()
