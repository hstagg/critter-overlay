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
## The tier rule (written down in design/behaviour-book/README.md):
##   - Each critter in a scene counts by its rarity: Common 0, Rare 1, Epic 2,
##     Legendary 3 (POINTS). A scene's points are the sum over who is in it.
##   - Points make a tier (tier_of): 0 Common, 1 Rare, 2 Epic, 3 to 5
##     Legendary, 6 or more Mythic. Only two Legendary visitors at once reach
##     Mythic, and two dragons are the rarest of those.
##   - A page's tier is the least it can be seen with: its cheapest cast.
##     Every everyday kind can come as a Common, so a page that one of them
##     can be in is Common; a page that needs a Legendary visitor is
##     Legendary; one that needs two is Mythic.
##   - Each sighting scores the same way, by the critters actually seen. The
##     page keeps its best, and its stamp shows that score's tier: seen with
##     a Rare kitten, the sniff's stamp is Rare. A better sighting upgrades
##     the stamp on the same page; a worse one changes nothing.
##
## Chapters, from the same tables (chapter_of): Legends (needs a Legendary),
## You started it (moves the player sets off: clothes, bond, a throw, a rub),
## Habits (moves three or more everyday kinds share), Quirks (the rest of the
## moves), Meetings (scenes any two can do) and Special pairs (scenes for
## named kinds).

const Behaviours := preload("res://behaviours.gd")
const Pairs := preload("res://pairs.gd")
const Species := preload("res://species.gd")
const Wear := preload("res://wear.gd")

const POINTS := {"common": 0, "rare": 1, "epic": 2, "legendary": 3}
const TIERS := ["common", "rare", "epic", "legendary", "mythic"]

const CHAPTERS := [
	["habits", "Habits", "What most critters do, most days."],
	["quirks", "Quirks", "What only some kinds of critter do."],
	["meetings", "Meetings", "What any two critters do when they meet."],
	["pairs", "Special pairs", "Scenes only a particular two can do."],
	["play", "You started it", "What they do when you dress them up, make friends, throw them or rub them."],
	["legends", "Legends", "Scenes with the rarest visitors in them."],
]

# A frame critter's clip that is a shared move under another name.
const SAME := {"clip:stretch": "stretch", "clip:sneeze": "sneeze", "clip:tailchase": "chase_tail"}

# Moments: page -> [the scene it happens in, the flag pairs.gd sets on that pair].
const MOMENTS := {"tail_nip": ["dragon_ring", "nipped"]}

# Kinds that only do their own scenes (pairs.gd _pick): never in an "any" side.
const OWN_SCENES_ONLY := ["dragon"]

# The bump is not in PAIRS (pairs.gd _bumps): any two that walk into each other.
const BUMP := "bump"

# id -> [name, the line in the book's own voice, the hint while unfound].
# The line is the book speaking, and may call the critters "little beasts";
# the hint is the app telling the player what to do, so it says "critters"
# and only what the game really does.
const WORDS := {
	# Habits
	"move:stretch": ["The stretch", "Front legs first, then the back, then a look round to see who noticed.", "Any critter, after sitting a while or waking from a nap."],
	"move:yawn": ["The yawn", "Wider than the head should allow. It is not embarrassed.", "Any critter. More likely after you have been away from the keyboard."],
	"move:sit_and_look": ["Sitting and looking", "It sits. It looks. Nothing is learned, and it seems content.", "Any critter, now and then, between walks."],
	"move:nap": ["The nap", "Curled up in the middle of your work, which is the point.", "Any critter, now and then. More likely when you go quiet for a while."],
	"move:groom": ["The wash", "Paw, lick, ear, repeat. Clean by its own standards.", "Most critters wash while sitting. Turtles and unicorns don't."],
	"move:ear_flick": ["The ear flick", "Something only it heard. It will not be sharing.", "Most critters, now and then. It is quick, so watch the ears."],
	"move:tail_swish": ["The tail swish", "The tail has opinions of its own.", "A critter with a proper tail, while sitting."],
	"move:look_at_cursor": ["Watching the pointer", "It follows your pointer closely and has no plans to help.", "Any critter, now and then, while your pointer moves about."],
	"move:scratch": ["The ear scratch", "A hind foot, an ear, and a look of deep relief.", "Kittens, rabbits, ducklings and hedgehogs get itchy."],
	"move:sneeze": ["The sneeze", "Small and sudden, followed by a look of betrayal.", "Any critter, without warning."],
	"move:shake_off": ["The shake", "Shaken from nose to tail, though nothing was on it.", "Any critter, now and then."],
	"move:listen": ["Listening", "Head up, ears on. Whatever it was, it has gone.", "Any critter, now and then, while sitting."],
	"move:wake_up": ["Waking up", "One eye, then the other, then a long blink about it.", "Catch a critter just as it wakes from a nap."],
	# Quirks
	"move:hunt": ["The hunt", "Low, still, a wiggle, a pounce. The pointer gets away every time.", "A kitten, when it is feeling lively."],
	"move:chase_tail": ["Chasing its tail", "It nearly had it.", "A kitten, when it is feeling lively."],
	"move:nose_twitch": ["The nose twitch", "Smelling everything at once, at speed.", "A rabbit, often. It is quick, so watch the nose."],
	"move:stand_lookout": ["On lookout", "Up on its hind legs to check the horizon. The horizon is fine.", "A rabbit, now and then."],
	"move:preen": ["The preen", "Every feather put back where it belongs, then checked again.", "A duckling, now and then."],
	"move:peck_ground": ["Pecking about", "There is nothing on your desk to eat. It checks anyway.", "A duckling, now and then."],
	"move:snuffle": ["The snuffle", "Nose down, very busy, not to be disturbed.", "A hedgehog, now and then."],
	"move:ball_up": ["Rolled up", "A ball of prickles, braced against nothing in particular.", "A hedgehog, often. They are shy."],
	"move:head_tuck": ["Head tucked in", "Inside the shell for a think. Please don't knock.", "A turtle, now and then."],
	"move:chitter": ["The chitter", "A long remark in squirrel. It sounded rude.", "A squirrel, now and then."],
	"move:belly_roll": ["The belly roll", "Over on its back, paws up, entirely at ease.", "An otter, now and then."],
	"move:panda_roll": ["The panda roll", "A forward roll, mostly by accident.", "A panda, now and then."],
	# When you play
	"move:dance": ["The dance", "A little dance. The headphones are responsible.", "Put disco headphones from the Shop on a critter, and wait."],
	"move:fly": ["Flying", "Up, round and down again. Gravity was told afterwards.", "Put an aviator cap from the Shop on a critter, and wait."],
	"move:celebrate": ["The celebration", "A jump for joy, and confetti from somewhere.", "Put a confetti crown from the Shop on a critter, and wait."],
	"move:hello": ["Saying hello", "A hop and a wave at your pointer. You are known here.", "Make friends with a kind (pop, dress, treat), then move your pointer near one."],
	"move:dizzy": ["The dizzy spell", "Spun round, set down, and not sure which way is up.", "Throw a critter so it spins round at least once."],
	"move:tickle": ["The tickle", "It squirms and giggles and does not want you to stop.", "Rub a critter with your pointer: back and forth over it."],
	# Legends
	"move:prance": ["The prance", "A rear and a skip, for nobody's benefit but its own.", "A unicorn. Unicorns are Legendary visitors and rarely come."],
	"move:fire": ["Breathing fire", "A short, warm remark. Keep paper well back.", "A dragon. Dragons are Legendary visitors and rarely come."],
	"move:smokerings": ["Smoke rings", "Three rings, each smaller and prouder than the last.", "A dragon, at its ease."],
	# Meetings
	"pair:sniff": ["The sniff", "One sniffs, the other allows it. Introductions are complete.", "Have two critters out at once. Most meetings start with a sniff."],
	"pair:stare_contest": ["A staring match", "Neither blinks. Then one flicks an ear, and that is that.", "Have two critters out at once. They meet as they walk about."],
	"pair:play_bow": ["The play bow", "Both bow low at the front. A game has been agreed.", "Have two critters out at once. They meet as they walk about."],
	"pair:mutual_groom": ["Washing together", "Two little beasts washing side by side, each doing it properly.", "Two critters that meet. A turtle or a unicorn only watches."],
	"pair:sit_together": ["Sitting together", "Side by side for a short doze, which is all company needs to be.", "Have two critters out at once. Sometimes they sit down together."],
	"pair:bump": ["The bump", "Two walk straight into each other, hop back, and act as if it never happened.", "Two critters walking straight at each other."],
	# Special pairs
	"pair:kitten_tussle": ["The kitten tussle", "Crouch, wiggle, pounce. Nobody won.", "Two kittens out at once. A treat from the Shop calls one."],
	"pair:near_miss": ["The near miss", "The kitten stalks, the rabbit bolts. Next time, says the kitten.", "A kitten and a rabbit out at once. A treat from the Shop calls one."],
	"pair:splash_play": ["Splashing about", "An otter and a duckling having a wash together. There is no water. They manage.", "An otter and a duckling out at once. A treat calls one."],
	"pair:hedgehog_defence": ["Prickles out", "A kitten comes too close and the hedgehog becomes a ball. The kitten thinks again.", "A hedgehog and a kitten out at once. A treat calls one."],
	"pair:panda_snuggle": ["The panda snuggle", "A panda settles beside a friend and starts to wash. The friend is now included.", "A panda that meets any other critter."],
	# Legends: the dragon's scenes
	"pair:dragon_campfire": ["The campfire", "The dragon lights a small fire. The panda takes the warm side and dozes.", "A dragon and a panda out at once."],
	"pair:dragon_acorn": ["The toasted acorn", "One acorn, lightly toasted, handed over with ceremony.", "A dragon and a squirrel out at once."],
	"pair:dragon_rain": ["A private cloud", "The dragon makes it rain on the otter, which is exactly what the otter wanted.", "A dragon and an otter out at once."],
	"pair:dragon_floss": ["Smoke candyfloss", "Spun from smoke for the rabbit. It tastes of nothing, and the rabbit is delighted.", "A dragon and a rabbit out at once."],
	"pair:dragon_roll": ["Rolling about", "A dragon and a hedgehog roll about together. Only one of them is prickly about it.", "A dragon and a hedgehog out at once."],
	"pair:dragon_aurora": ["Round the sky", "The dragon takes the unicorn up for a lap of the sky. A rainbow is left behind.", "A dragon and a unicorn out at once. Both are Legendary visitors."],
	"pair:dragon_mouse": ["The smoke mouse", "The dragon puffs out a mouse of smoke for the kitten to hunt. The mouse wins.", "A dragon and a kitten out at once."],
	"pair:dragon_surf": ["Surfing", "The dragon lies down as a river and the duckling surfs it.", "A dragon and a duckling out at once."],
	"pair:dragon_ride": ["A ride on the head", "The turtle goes up on the dragon's head and sees the desk from above, at last.", "A dragon and a turtle out at once."],
	"pair:dragon_hoard": ["The hoard", "The dragon curls round the golden kitten and keeps it. Dragons know gold when they see it.", "A dragon and a golden kitten out at once. Both are Legendary visitors."],
	"pair:dragon_ring": ["Two dragons", "Two dragons rise and circle a pearl, nose to tail, until it bursts into fireworks.", "Two dragons out at once."],
	"moment:tail_nip": ["The tail nip", "Round and round, and then one of them bites. Nobody mentions it.", "Two dragons circling. It does not happen every time."],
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
			if b in perk_moves() and Species.row(sp).get("wears", true) == false:
				continue   # a kind with no clothes drawn never wears a perk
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
			return "play"
		var everyday: int = p.who[0].filter(func(sp): return not Species.is_special(sp)).size()
		return "habits" if everyday >= 3 else "quirks"
	var any: bool = p.who.all(func(side): return side.size() >= Species.DATA.size() - OWN_SCENES_ONLY.size())
	return "meetings" if any else "pairs"


static func chapter_name(id: String) -> String:
	for ch in CHAPTERS:
		if ch[0] == id:
			return ch[1]
	return id.capitalize()


static func plain_name(act: String) -> String:
	var n := act.trim_prefix("clip:").replace("_", " ")
	return n[0].to_upper() + n.substr(1) if n != "" else n


static func plain_hint(who: Array) -> String:
	# "A kitten and a rabbit.", "Any little beast.": a page with no words yet.
	var parts := []
	for side in who:
		if side.size() >= Species.DATA.size() - OWN_SCENES_ONLY.size():
			parts.append("any little beast")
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
	return [sp, Species.version_for(sp, tier), variant]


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
