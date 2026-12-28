extends RefCounted
## The Little Beast Behaviour Book ("Behaviour Book" for short): a page for
## everything the critters do, ticked off once the player has seen it, with
## its scene played again in the page by the real critters
## (gui/book_stage.gd, gui/book_page.gd; design/behaviour-book/).
##
## Every page is read from the game's own tables, so a new move or scene has
## a page by itself:
##   a move     each behaviour in behaviours.gd REGISTRY, and each clip of a
##              frame critter's own (species.gd idles "clip:<name>"). A clip
##              named like a shared move joins that move's page (SAME): the
##              dragon's stretch is a stretch.
##   a scene    each pair in pairs.gd PAIRS, and the bump (pairs.gd _bumps).
##              A scene any two can do is one page, not one per pairing.
##   a moment   something rarer inside a scene (MOMENTS): the tail nip in two
##              dragons' ring. Only where the scene is.
## Words are written per page in WORDS. A page with none (a new move) gets
## plain words made from its table, so it is never blank.
##
## The tier rule (design/behaviour-book/README.md has the reasoning):
##   - Each critter in a scene counts for its rarity: Common 0, Rare 1, Epic 2,
##     Legendary 3 (POINTS). Each step up is several times rarer than the last,
##     so adding the points up follows how rarely such a cast meets.
##   - The sum makes the tier (tier_of): 0 Common, 1 Rare, 2 Epic, 3 to 5
##     Legendary, 6 Mythic. Mythic takes two Legendary visitors in one scene.
##   - An unseen page shows the least it can be seen with. A page a Common
##     critter can do is Common; one that needs a Legendary visitor is
##     Legendary; two dragons are Mythic, and close the book.
##   - A sighting is scored by the critters that were in it, and stamps the page
##     with its tier. A better one later stamps over it; a lesser one only adds
##     to the count.
##
## Chapters, from the same tables (chapter_of): Everyday habits (moves three or
## more everyday kinds share), Party tricks (the rest of the moves), Because of
## you (moves the player sets off: clothes, bond, a throw, a rub), Chance meetings (scenes
## any two can do), Friends and rivals (scenes for named kinds) and Legends
## (whatever needs a Legendary visitor).

const Behaviours := preload("res://behaviours.gd")
const Pairs := preload("res://pairs.gd")
const Species := preload("res://species.gd")
const Wear := preload("res://wear.gd")

const POINTS := {"common": 0, "rare": 1, "epic": 2, "legendary": 3}
const TIERS := ["common", "rare", "epic", "legendary", "mythic"]

const CHAPTERS := [
	["habits", "Everyday habits", "Things most critters do by themselves, most days."],
	["tricks", "Party tricks", "Things only one kind of critter does."],
	["yours", "Because of you", "Things they only do because of you."],
	["meetings", "Chance meetings", "Nearly any two critters out at once may do these."],
	["friends", "Friends and rivals", "Scenes that need two particular kinds."],
	["legends", "Legends", "Nothing here happens without a Legendary visitor."],
]

# A frame critter's clip that is a shared move under another name.
const SAME := {"clip:stretch": "stretch", "clip:sneeze": "sneeze", "clip:tailchase": "chase_tail"}

# Moments: page -> [the scene it happens in, the flag set on that pair once it
# has, the flag that says it is going to: the book's replay sets that one].
const MOMENTS := {"tail_nip": ["dragon_ring", "nipped", "nip"]}

# Kinds that only do their own scenes (pairs.gd _pick): never in an "any" side.
const OWN_SCENES_ONLY := ["dragon"]

# The bump is not in PAIRS (pairs.gd _bumps): any two that walk into each other.
const BUMP := "bump"

# id -> [name, note, hint].
# The note is the keeper's, written once the page is found: dry, one or two
# sentences, never explaining the joke, and never sure who is in charge. The
# hint is the app talking to somebody who has not seen it yet: who, then one
# true thing to look for, and it stops before the joke.
const WORDS := {
	# Everyday habits
	"move:stretch": ["The long stretch", "Everything goes forward except the back half, which stays where it was.", "Any critter, most often just after a nap. It takes its time."],
	"move:yawn": ["A very big yawn", "Bigger than the beast it came out of. We have measured both.", "Nearly any critter, and more of them late at night."],
	"move:sit_and_look": ["A good look round", "Looked left. Looked right. Has reached no conclusions.", "Nearly any critter that has stopped walking. Watch where the eyes go."],
	"move:nap": ["The nap", "Asleep in a work area during working hours. No action taken.", "Any critter. Let it sleep until it wakes by itself."],
	"move:groom": ["Wash day", "Washed its face, then washed it again. The rest can wait.", "Nearly any critter, paw by paw. Turtles, unicorns and dragons do not wash."],
	"move:ear_flick": ["The ear flick", "A fly, possibly. Or a thought.", "Any critter except a turtle, a unicorn or a dragon. It is over in a blink."],
	"move:tail_swish": ["The tail swish", "The front half is calm. The back half has news.", "A kitten, rabbit, squirrel, otter or unicorn. Watch the end facing away."],
	"move:look_at_cursor": ["Pointer watching", "Eyes on the pointer. It suspects there is somebody behind it.", "Nearly any critter. Move your pointer near one and see whose eyes follow."],
	"move:scratch": ["That one itch", "It has found the spot. Kindly come back later.", "A kitten, rabbit, duckling or hedgehog, when it stops for a good scratch."],
	"move:sneeze": ["The sneeze", "Nobody was more surprised than the nose.", "Any critter. There is a moment just before it when you can tell."],
	"move:shake_off": ["The full shake", "Starts at the ears, leaves by the tail. We do not know where it goes after that.", "Nearly any critter. The eyes shut first. Then stand clear."],
	"move:listen": ["Something out there", "It heard a noise. We have agreed not to look into it.", "Nearly any critter with its head on one side. Whatever it heard, you did not."],
	"move:wake_up": ["Back from a nap", "Awake, in the sense that the eyes are open.", "Be there as a critter's nap ends. If it stretches, that is another page."],
	# Party tricks
	"move:hunt": ["The hunt", "Stalked the pointer for some time. The pointer is still at large.", "A kitten that goes low and wiggles. What comes next is quick."],
	"move:chase_tail": ["Chasing its tail", "Gaining on it, by its own account. It has said so for weeks.", "A kitten that has started going round. Let it finish."],
	"move:nose_twitch": ["The busy nose", "Reads the air like a newspaper, headlines first.", "A rabbit. Lean in and watch the nose. It is quick."],
	"move:stand_lookout": ["On lookout", "Stood guard over all of us, very briefly.", "A rabbit, up on its back legs. Nobody asked it to."],
	"move:preen": ["Feathers in order", "Put every feather back in its place. They were all in their places.", "A duckling with its beak under one wing. It may take a while."],
	"move:peck_ground": ["Crumb patrol", "Found no crumbs, and would like to know who has been cleaning.", "A duckling. Watch for three quick pecks at the floor."],
	"move:snuffle": ["Snuffling about", "On the trail of a smell. The smell appears to be the hedgehog.", "A hedgehog with its nose to the ground. It is following something."],
	"move:ball_up": ["The prickly ball", "Closed to visitors. No opening times are given.", "A hedgehog, suddenly round. They do it often."],
	"move:head_tuck": ["Nobody home", "Went indoors. Is always indoors, if you think about it.", "A turtle that has gone quiet. Look for the face."],
	"move:chitter": ["A piece of its mind", "We wrote down every word and will not be repeating them.", "A squirrel with something to say. The tail joins in."],
	"move:belly_roll": ["Sunny side up", "Showed us its belly. This was a display and not an invitation.", "An otter lying down. It has its own way of doing it."],
	"move:panda_roll": ["Head over heels", "Set off as a panda and arrived as a panda. In between it was a wheel.", "A panda that has started to tip. It does not stop there."],
	# Because of you
	"move:dance": ["The dance", "It knows one dance. We have not told it that there are more.", "Put the Shop's disco headphones on a critter and give it a few minutes."],
	"move:fly": ["Take-off", "It flew. It has asked us not to make a fuss.", "Put the Shop's aviator cap on a critter. It leaves when it is ready."],
	"move:celebrate": ["Hip hip hooray", "Cause of the party unknown. Guests: one.", "Put the Shop's confetti crown on a critter, then stand well back."],
	"move:hello": ["It knows you", "Saw who it was, and left the ground. Only slightly.", "Fill a critter's first Bond heart, then bring your pointer close to it."],
	"move:dizzy": ["Seeing stars", "Landed some time ago. Still going round.", "Give a critter a good firm throw. Any harder and it goes home."],
	"move:tickle": ["Ticklish", "Every one of them is ticklish. Not one of them will admit it.", "Rub your pointer back and forth over a critter. Do not press anything."],
	# Chance meetings
	"pair:sniff": ["How do you do", "Names were exchanged, by nose.", "Any two critters. One walks over, the other waits to be introduced."],
	"pair:stare_contest": ["The staring match", "Neither would look away. In the end we had to.", "Any two critters gone very still. Do not take sides."],
	"pair:play_bow": ["Shall we play", "Two very formal bows, followed by nothing formal at all.", "Any two critters that bow to each other. Be ready for what comes next."],
	"pair:mutual_groom": ["You missed a bit", "Washed side by side. Both noticed something, and neither liked to say.", "Any two critters washing at once. Turtles and unicorns only look on."],
	"pair:sit_together": ["Keeping company", "Sat together and said nothing. It went very well.", "Any two critters that meet and settle down for a doze. Leave them to it."],
	"pair:bump": ["Right of way", "One was going straight on. So was the other.", "Two critters walking straight at each other. Do not warn them."],
	# Friends and rivals
	"pair:kitten_tussle": ["The kitten tussle", "Crouch, wiggle, pounce. It was over before either of them had a plan.", "Two kittens, both low and wiggling. Missing one? A Shop treat calls it."],
	"pair:near_miss": ["The one that got away", "It was close, says the kitten. It was not, says the rabbit.", "A kitten going low near a rabbit. Missing one? A Shop treat calls it."],
	"pair:splash_play": ["Splashing about", "Everything a good splash needs except the water.", "An otter with an idea, near a duckling. Missing one? A Shop treat calls it."],
	"pair:hedgehog_defence": ["Not today, kitten", "The kitten made its case. The hedgehog answered on all sides at once.", "A hedgehog and a kitten, a little too close. Missing one? A Shop treat calls it."],
	"pair:panda_snuggle": ["Is this seat taken", "There was plenty of room. The panda sat here anyway.", "A panda out with almost anybody. Watch it look for somewhere to sit."],
	# Legends
	"move:prance": ["The prance", "Unicorns never show off. We have this from the unicorn.", "A unicorn. It is a Legendary visitor: a long wait, then a small parade."],
	"move:fire": ["A small fire", "One breath of fire. Then it sat as though it had been somebody else.", "A dragon. It is a Legendary visitor, so it may be a long wait."],
	"move:smokerings": ["Smoke rings", "Blows them with great care, and watches each one leave home.", "A dragon with nothing much to do. Look for the first small puff."],
	"pair:dragon_campfire": ["Campfire", "There was going to be a story. The panda was asleep before it began.", "A dragon and a panda out at once. One of them has brought the fire."],
	"pair:dragon_acorn": ["Lightly toasted", "The squirrel had been saving that acorn. Now it knows what for.", "A dragon and a squirrel out at once. Watch what the squirrel has brought."],
	"pair:dragon_rain": ["Rain, by request", "A small cloud, for one otter. It lay down underneath, to get the most of it.", "A dragon and an otter out at once. Somebody is about to get wet."],
	"pair:dragon_floss": ["Candyfloss", "Spun out of smoke and gone in a moment. The rabbit has formed a queue.", "A dragon and a rabbit out at once. Watch what the smoke turns into."],
	"pair:dragon_roll": ["On a roll", "They rolled off opposite ways round a circle. We could see it coming.", "A dragon and a hedgehog out at once. Give them plenty of room."],
	"pair:dragon_aurora": ["The scenic route", "The dragon took the unicorn once round the sky, with all the lights on.", "A dragon and a unicorn out at once. If it happens, look up."],
	"pair:dragon_mouse": ["A mouse of smoke", "The kitten stalked it, pounced on it, and caught a sneeze.", "A dragon and a kitten out at once. The kitten has seen something move."],
	"pair:dragon_surf": ["Good waves today", "Conditions were excellent. Conditions were a dragon.", "A dragon and a duckling out at once. The sea is nowhere near."],
	"pair:dragon_ride": ["Up in the world", "It has never been this high before. It would like to go again.", "A dragon and a turtle out at once. The turtle has always wondered."],
	"pair:dragon_hoard": ["Finders keepers", "Dragons collect gold. Nobody had told the golden kitten.", "A dragon and a golden kitten out at once. Gold has been noticed."],
	"pair:dragon_ring": ["Two dragons", "There are no notes for this one. We put down the pencil and watched.", "Two dragons out at once. Hardly anybody has seen it."],
	"moment:tail_nip": ["The nip", "At the loveliest moment of all, one of them bit the other on the tail.", "Two dragons, and a little luck. They do not always do it."],
}

# How far into its scene a page's shadow stands still, as a part of the whole:
# the moment that says most about it. Half way where nothing is said.
const POSES := {
	"move:hunt": 0.85, "move:chase_tail": 0.65, "move:panda_roll": 0.24, "move:celebrate": 0.3,
	"move:tail_swish": 0.15, "move:sneeze": 0.85, "move:prance": 0.02, "pair:near_miss": 0.85,
	# As they meet: a ball has no eyes to see it by, and two that have bumped are one shape.
	"pair:hedgehog_defence": 0.0, "pair:bump": 0.0,
	# The dragon has no eyes to know it by: its head clear of its own flame, and of whoever it is with.
	"move:fire": 0.8, "pair:dragon_acorn": 0.35, "pair:dragon_floss": 0.2, "pair:dragon_aurora": 0.35, "pair:dragon_ring": 0.05,
}

static var _pages: Array = []
static var _by_id := {}


static func pages() -> Array:
	# Every page, in chapter order, then the order of the tables.
	if _pages.is_empty():
		_build()
	return _pages


static func page(id: String) -> Dictionary:
	if _pages.is_empty():
		_build()
	return _by_id.get(id, {})


static func has(id: String) -> bool:
	return not page(id).is_empty()


static func rebuild() -> void:
	# Built again from the tables (a test that changes them).
	_pages = []
	_by_id = {}


static func _build() -> void:
	var out := []
	# Moves: the registry, then each kind's own clips.
	var acts := []
	for b in Behaviours.REGISTRY:
		acts.append(str(b))
	for sp in Species.DATA:
		for b in Species.row(sp)["idles"]:
			var s := str(b)
			if s.begins_with("clip:") and not SAME.has(s) and not s in acts:
				acts.append(s)
	for b in acts:
		var who := _who_moves(b)
		if who.is_empty():
			continue   # nobody in the cast does it (a registry entry for a kind not here)
		out.append(_make("move:" + b.trim_prefix("clip:"), "move", b, [who]))
	# Scenes.
	for n in Pairs.PAIRS:
		var d: Array = Pairs.PAIRS[n]
		var sides := [_side(d[3], d[4], n), _side(d[4], d[3], n)]
		if sides[0].is_empty() or sides[1].is_empty():
			continue
		out.append(_make("pair:" + str(n), "pair", str(n), sides))
	out.append(_make("pair:" + BUMP, "pair", BUMP, [_side([], [], BUMP), _side([], [], BUMP)]))
	# Moments, where their scene is.
	for m in MOMENTS:
		var scene: String = MOMENTS[m][0]
		for p in out:
			if p.id == "pair:" + scene:
				var mp := _make("moment:" + str(m), "moment", scene, p.who)
				mp["flag"] = MOMENTS[m][1]
				out.append(mp)
				break
	lay_out(out)


static func lay_out(out: Array) -> void:
	# In chapter order, keeping the tables' order within each.
	var sorted := []
	for ch in CHAPTERS:
		for p in out:
			if p.chapter == ch[0]:
				sorted.append(p)
	_pages = sorted
	_by_id = {}
	for i in _pages.size():
		_pages[i]["n"] = i   # its place in the book: neighbours are drawn by different kinds
		_by_id[_pages[i].id] = _pages[i]


static func _who_moves(b: String) -> Array:
	# The kinds that do this move. Moves from clothes, bond, a throw or a rub:
	# any kind that can wear clothes or be met (everyone).
	var who := []
	for sp in Species.DATA:
		var idles: Array = Species.row(sp)["idles"]
		if b in idles:
			who.append(sp)
			continue
		for c in SAME:
			if SAME[c] == b and c in idles:
				who.append(sp)
				break
	if who.is_empty() and (b in perk_moves() or Behaviours.entry(b).get("w", 1.0) == 0.0):
		for sp in Species.DATA:
			if sp in OWN_SCENES_ONLY or b in perk_moves() and Species.row(sp).get("wears", true) == false:
				continue   # a kind with no clothes drawn never wears a perk, and the dragon has none of these moves
			who.append(sp)
	return who


static func perk_moves() -> Array:
	var out := []
	for id in Wear.PERKS:
		if Wear.PERKS[id].has("behaviour"):
			out.append(str(Wear.PERKS[id].behaviour))
	return out


static func perk_item(b: String) -> String:
	# The clothes that give a move (wear.gd PERKS), or "".
	for id in Wear.PERKS:
		if str(Wear.PERKS[id].get("behaviour", "")) == b:
			return str(id)
	return ""


static func _side(names: Array, other: Array, scene: String) -> Array:
	# Who can be on one side of a scene: the kinds named, or for an empty
	# side any kind but those that keep to their own scenes. A side may hold
	# one of those only where the scene names it (pairs.gd _pick).
	if not names.is_empty():
		return names.filter(func(sp): return Species.has(sp))
	return Species.DATA.keys().filter(func(sp): return not sp in OWN_SCENES_ONLY or sp in other)


static func _make(id: String, kind: String, act: String, who: Array) -> Dictionary:
	var pts := 0
	for side in who:
		pts += cheapest(side)
	var p := {"id": id, "kind": kind, "act": act, "who": who, "points": pts, "tier": tier_of(pts)}
	p["full"] = who.any(func(side): return side.all(func(sp): return Species.full_only(sp)))
	p["chapter"] = chapter_of(p)
	var w: Array = WORDS.get(id, [])
	p["name"] = str(w[0]) if w.size() > 0 else plain_name(act)
	p["line"] = str(w[1]) if w.size() > 1 else ""
	p["hint"] = str(w[2]) if w.size() > 2 else plain_hint(who)
	return p


static func base_points(sp: String) -> int:
	# The least a kind can come as: Common, or Legendary for a visitor.
	return POINTS.legendary if Species.is_special(sp) else POINTS.common


static func cheapest(side: Array) -> int:
	var best := 99
	for sp in side:
		best = mini(best, base_points(sp))
	return 0 if best == 99 else best


static func flag_of(p: Dictionary) -> String:
	# What its scene must be told to do, when the page is of a moment inside it.
	return MOMENTS[p.id.trim_prefix("moment:")][2] if p.kind == "moment" else ""


static func tier_of(points: int) -> String:
	if points >= 6:
		return "mythic"
	if points >= 3:
		return "legendary"
	return TIERS[maxi(0, points)]


static func chapter_of(p: Dictionary) -> String:
	if p.points >= POINTS.legendary:
		return "legends"
	if p.kind == "move":
		var e: Dictionary = Behaviours.entry(p.act)
		if p.act in perk_moves() or (not e.is_empty() and float(e.get("w", 1.0)) == 0.0):
			return "yours"
		var everyday: int = p.who[0].filter(func(sp): return not Species.is_special(sp)).size()
		return "habits" if everyday >= 3 else "tricks"
	var any: bool = p.who.all(func(side): return side.size() >= Species.DATA.size() - OWN_SCENES_ONLY.size())
	return "meetings" if any else "friends"


static func chapter_name(id: String) -> String:
	for ch in CHAPTERS:
		if ch[0] == id:
			return ch[1]
	return id.capitalize()


static func plain_name(act: String) -> String:
	var n := act.trim_prefix("clip:").replace("_", " ")
	return n[0].to_upper() + n.substr(1) if n != "" else n


static func plain_hint(who: Array) -> String:
	# "A kitten and a rabbit.", "Any critter.": a page with no words yet.
	var parts := []
	for side in who:
		if side.size() >= Species.DATA.size() - OWN_SCENES_ONLY.size():
			parts.append("any critter")
		elif side.size() == 1:
			parts.append(_a(str(side[0]).replace("_", " ")))
		else:
			parts.append("some kinds")
	var s := " and ".join(parts)
	return s[0].to_upper() + s.substr(1) + "."


static func _a(n: String) -> String:
	return ("an " if n[0] in "aeiou" else "a ") + n


# --- Sightings -----------------------------------------------------------------

static func page_for_move(b: String) -> String:
	# The page a finished move ticks: "" if none (a homemade critter's own clip).
	var act: String = SAME.get(b, b)
	var id := "move:" + act.trim_prefix("clip:")
	return id if has(id) else ""


static func cast_key(species: String, tier: String, variant := "") -> String:
	# One critter of a sighting, as the Collection keys it: "kitten:rare",
	# "dragon:legendary:jade".
	return "%s:%s" % [species, tier] if variant == "" else "%s:%s:%s" % [species, tier, variant]


static func cast_points(cast: Array) -> int:
	var pts := 0
	for k in cast:
		pts += int(POINTS.get(str(k).split(":")[1] if str(k).split(":").size() > 1 else "common", 0))
	return pts


static func unpack(key: String) -> Array:
	# A cast key as [species, version, variant] for book_stage.gd.
	var parts := key.split(":")
	var sp := parts[0]
	var tier := parts[1] if parts.size() > 1 else "common"
	var variant := parts[2] if parts.size() > 2 else ""
	if not Species.has(sp):
		return [sp, "", ""]   # another version's: no name or colour of ours
	if not variant in Species.variants(sp):
		variant = ""   # a colour of another version's: its own first one
	return [sp, Species.version_for(sp, tier), variant]


static func fits(p: Dictionary, cast: Array) -> bool:
	# Whether these are the ones it takes, each on its side: a save by hand, or
	# from a version whose scene took others, may name any.
	return cast.size() == p.who.size() and range(cast.size()).all(func(i): return unpack(str(cast[i]))[0] in p.who[i])


# Whose shadow stands on a page any of several can fill, where the turn in the
# book picks one whose shape says little.
const FACES := {"move:tail_swish": "kitten", "move:look_at_cursor": "rabbit"}


static func default_cast(p: Dictionary) -> Array:
	# Who plays a page not yet seen (its shadow) and a page the Admin page
	# ticks: for a side any kind can take, an everyday kind picked by the
	# page's place in the book, so neighbouring pages are drawn by different
	# kinds; else the kind named. Each comes as its least: Common, or
	# Legendary for a visitor.
	var out := []
	var h := int(p.get("n", absi(hash(p.id))))
	for side in p.who:
		var pool: Array = side.filter(func(sp): return not Species.is_special(sp))
		if pool.is_empty():
			pool = side
		var taken: Array = out.map(func(k): return str(k).split(":")[0])
		var free: Array = pool.filter(func(sp): return not sp in taken)
		if free.is_empty() or p.kind == "move":
			free = pool
		var sp: String = str(free[(h + 7 * out.size()) % free.size()])
		if FACES.get(p.id, "") in free:
			sp = FACES[p.id]
		out.append(cast_key(sp, "legendary" if Species.is_special(sp) else "common"))
	return out


static func best_points(p: Dictionary) -> int:
	# The best a sighting of this page can score: each side's rarest kind at
	# its top version (species.gd rarity_max).
	var pts := 0
	for side in p.who:
		var top := 0
		for sp in side:
			top = maxi(top, int(POINTS.get(str(Species.row(sp).get("rarity_max", "epic")), 0)))
		pts += top
	return pts


static func can_be_in(p: Dictionary, sp: String) -> bool:
	return p.who.any(func(side): return sp in side)


static func locked(p: Dictionary, full: bool) -> bool:
	# Free sees a page that needs a full-only kind as locked (split step 4).
	return not full and bool(p.full)

static func rungs(p: Dictionary) -> Array:
	# The stamps this page can carry, least first.
	return TIERS.slice(TIERS.find(p.tier), TIERS.find(tier_of(best_points(p))) + 1)


static func next_stamp(p: Dictionary, best: int) -> String:
	# How to better a stamp of `best` points, in words; "" at its best.
	var ladder := rungs(p)
	var i := ladder.find(tier_of(best)) + 1
	if i >= ladder.size() or best > best_points(p):   # more than it can have: a save from another version
		return ""
	var t: String = ladder[i]
	var two: bool = p.who.size() > 1
	var how := ""
	match t:
		"rare": how = "with a Rare critter"
		"epic": how = "with an Epic critter or two Rare ones" if two else "from an Epic critter"
		"legendary": how = "with a Legendary visitor, or an Epic critter and a Rare one" if two else "from a Legendary visitor"
		"mythic": how = "with two Legendary visitors"
	if not two and t == "rare":
		how = "from a Rare critter"
	return "For %s stamp, see it %s." % ["an Epic" if t == "epic" else "a " + t.capitalize(), how]


static func did(seen: Dictionary, id: String, sp: String) -> bool:
	# Whether a kind has done a page itself: kept in the save ("by"), or in
	# the cast of the best stamp, which is all an older save has. "" for anybody.
	if not seen.has(id):
		return false
	return sp == "" or sp in seen[id].get("by", []) or seen[id].get("cast", []).any(func(k): return str(k).get_slice(":", 0) == sp)


static func find(seen: Dictionary, by := {}) -> Array:
	# The pages that answer every filter given, in the book's order:
	# chapter, critter (who can be in it), stamp (the one it carries, or for
	# a page not seen the least it would) and seen ("seen", "not", "new"; with
	# a critter, whether that critter has done it).
	# Typed words put the pages with them in their names before the rest.
	var ask: String = by.get("words", "")
	var out := _found(seen, by)
	if ask.strip_edges() == "":
		return out
	return out.filter(func(p): return named(p, ask)) + out.filter(func(p): return not named(p, ask))


static func _found(seen: Dictionary, by: Dictionary) -> Array:
	return pages().filter(func(p):
		var got: bool = seen.has(p.id)
		if by.get("chapter", "") != "" and p.chapter != by.chapter:
			return false
		if by.get("critter", "") != "" and not can_be_in(p, by.critter):
			return false
		if by.get("stamp", "") != "" and (not got or tier_of(int(seen[p.id].best)) != by.stamp):
			return false
		if by.has("ids") and not p.id in by.ids:
			return false
		if not _says(p, by.get("words", "")):
			return false
		match by.get("seen", ""):
			"seen": return did(seen, p.id, by.get("critter", ""))
			"not": return not did(seen, p.id, by.get("critter", ""))
			"new": return got and seen[p.id].get("new", false) == true
		return true)


static func _says(p: Dictionary, words: String) -> bool:
	# Whether a page answers to typed words: its name, how to see it, what
	# the move is called in the game and who can be in it. Not its line,
	# which is for whoever has seen it.
	if not p.has("on"):
		p["on"] = " ".join([p.name, p.hint, p.act] + p.who.map(func(side): return " ".join(side))).to_lower().replace("_", " ")
	return _all_in(words, p.on)


static func named(p: Dictionary, words: String) -> bool:
	return _all_in(words, str(p.name).to_lower())


static func _all_in(words: String, text: String) -> bool:
	return Array(words.to_lower().split(" ", false)).all(func(one): return one in text)


static func could(p: Dictionary, out: Array) -> Array:
	# Which of the critters out now could do this page, one for each side; []
	# if they cannot.
	var sides: Array = p.who
	for i in out.size():
		if not out[i] in sides[0]:
			continue
		if sides.size() == 1:
			return [out[i]]
		for j in out.size():
			if j != i and out[j] in sides[1]:
				return [out[i], out[j]]
	return []
