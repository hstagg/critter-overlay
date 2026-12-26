extends "res://gui/book_album.gd"
## The Behaviour Book opening straight on its cards, with no first page: one of
## the layouts that lost (design/behaviour-book), kept to try on the Admin page.


func _init(window: Window) -> void:
	super(window)
	fronted = false
	stage_size = Vector2(734, 250)
	spare = 230.0
