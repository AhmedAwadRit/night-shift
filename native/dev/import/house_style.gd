@tool
extends EditorScenePostImport
# Runs on every model as it comes into the project.


func _post_import(scene: Node) -> Object:
	HouseMaterial.dress_all(scene)
	return scene
