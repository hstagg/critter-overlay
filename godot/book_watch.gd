extends Node
## What the player has seen, kept in the Behaviour Book (book.gd,
## economy.gd record_page): a move or a scene played to its end on the desk
## while somebody is there to see it.
##
## main.gd hands it every critter that arrives (watch()) and the pairs' own
## signal (pairs.gd seen). A walker along the screen's edges counts like any
## other. A move cut short, one done while the player is away or the app is
## paused or hidden behind a film, and anything a homemade critter does (they
## are outside the tiers) or one called in creator mode (it could fill the book
## to order) is not a sighting. Nor is a page by a kind that has no part in it:
## a dragon somebody rubs only sits there. Replays in the
## book are played by other critters on another stage and never come here.
##
## Pop-ups. On a first day nearly everything is a new page, so they are held
## back: the first page ever and anything Legendary or Mythic is told of
## first, the rest at most every GAP seconds, gathered into one note, and all
## when the player is free (main.gd note_when_free). A better
## stamp is told of from Epic up; a Rare one waits in the book, marked New.
## Arrival notes switched off (world.notes) switches these off too, and with
## them set to Epic or Legendary only a page with that stamp is told of, after
## the first ever. None comes while the player is away, nor in the first
## seconds a new player has their first two critters.

signal kept(page: String, how: String)   # "first", "better" or "who" (economy.gd record_page): an open book page draws itself again

const Book := preload("res://book.gd")
const Species := preload("res://species.gd")

const GAP := 600.0

var main: Node
var waiting := []                 # pages to tell of
var better := []                  # those of them that are not new, only better stamped
var _since := GAP                 # s since the last pop-up
var hold := 0.0                   # s without one yet: a new player's first note has the screen to itself (main.gd _first_critters)


func watch(h) -> void:
	h.critter.behaviour_done.connect(func(b: String): moved(h, b))


func moved(h, b: String) -> void:
	if is_instance_valid(h) and h.state == "live" and (b != "wake_up" or h.critter.woken):   # with no nap before it, it is not back from one
		keep(Book.page_for_move(b), [h])


func met(scene: String, a, b, p) -> void:
	keep("pair:" + scene, [a, b])
	if p != null:
		moments(p, a, b)


func moments(p, a, b) -> void:
	# Something rarer inside a scene, once each time it happens.
	for m in Book.MOMENTS:
		if Book.MOMENTS[m][0] == p.name and p.get_meta(Book.MOMENTS[m][1], false) and not p.has_meta("kept_" + str(m)):
			p.set_meta("kept_" + str(m), true)
			keep("moment:" + str(m), [a, b])


func watched() -> bool:
	return not (main.presence.away or main.paused or main.busy_hidden)


func keep(page: String, who: Array) -> void:
	if not Book.has(page) or not watched() or who.any(func(h): return h.called or not Book.can_be_in(Book.page(page), h.species)):
		return
	# A visitor is Legendary however it was rolled: with Rarity tiers off, everyone out is called Common.
	var cast := who.map(func(h): return Book.cast_key(h.species, "legendary" if Species.is_special(h.species) else h.tier, main._variant_of(h)))
	var first_ever: bool = main.economy.book.is_empty()
	var points := Book.cast_points(cast)
	var how: String = main.economy.record_page(page, cast, points)
	if how == "":
		return
	main.economy.save()   # now, not within the minute: Windows shutting down ends the app with no chance to save
	kept.emit(page, how)
	if how == "who" or how == "better" and points < Book.POINTS.epic:   # another kind at it is seen in the book
		return
	var notes: String = main.settings.value("world.notes")
	if not first_ever and (notes == "off" or notes != "rare" and points < int(Book.POINTS.get(notes, 0))):
		return
	if not page in waiting:
		waiting.append(page)
		if how == "better":
			better.append(page)
	if first_ever or points >= Book.POINTS.legendary:
		_since = GAP


func _process(delta: float) -> void:
	_since += delta
	hold = maxf(0.0, hold - delta)
	if waiting.is_empty() or _since < GAP or hold > 0.0 or main._quiet() or main.presence.away:   # nobody there: it waits for them
		return
	# Not those read in the book meanwhile, nor any from before it was started over.
	var pages := waiting.filter(func(id): return id in main.economy.book_new())
	var bettered := better
	waiting = []
	better = []
	if pages.is_empty():
		return
	_since = 0.0
	if main.settings.value("world.notes") != "off":
		main.note_when_free(func(): _tell(pages, bettered), true)


func _tell(pages: Array, bettered: Array) -> void:
	# It may have waited half an hour for the player to be free: the same again.
	pages = pages.filter(func(id): return id in main.economy.book_new())
	if not pages.is_empty() and main.settings.value("world.notes") != "off":
		main.toasts.show_pages(pages, main.economy.book, bettered)
