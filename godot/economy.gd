extends Node
## The focus economy: luck, berries, session gifts, the welcome-back after a
## break, rarity rolls for visitors, the Collection, and saving.
##
## The rules. tools/economy_sim.py reads the numbers below and checks them
## against the pacing targets (docs/v3-launch-plan.md, Game design rules):
##   - Only time present counts. Breaks under 30 minutes do not end a
##     session; idle minutes simply do not count.
##   - Luck multiplies the odds of rare, epic and legendary visitors. It rises
##     with session time, from 1x to 3x at two hours, most of it in the first
##     hour. A long break halves it; a night away (six hours or more) resets
##     it. Midnight does not: working across it keeps the session. After five
##     hours of focus in a day it grows at a quarter of the pace.
##   - Berries: one a minute of focus, a quarter of that after five hours in a
##     day, plus the day's first-session bonus, the gifts and the welcome-backs.
##     Berries are only ever earned.
##   - Gifts at 25, 50, 90 and 150 minutes of session focus. What is inside is
##     a surprise; that a gift is coming is not. An item is guaranteed by the
##     sixth gift without one.
##   - Coming back from a 5 to 30 minute break: the critters found something.
##   - Nothing is ever taken away.
##   - Codes (codes.gd, docs/codes-plan.md): a pack's things are owned through
##     the codes store, never copied into `owned`, and are never sold, given
##     as gifts or brought as presents. A creator code's berries are paid once
##     per code (code_purses_paid), in the same save as the berries; Start
##     over pays them again on the next launch.
##   - Rare Hour: an hour a day, 15:00 by default, when rare, epic and
##     legendary are twice as likely, on top of luck.
##   - The day's first rarity roll is Rare or better (78% Rare, 20% Epic,
##     2% Legendary, within the species' cap). v2.0 had 70/20/10.
##   - The Behaviour Book (book.gd) keeps a page for each move and scene seen
##     to its end: when first seen, how often, and the best sighting by the
##     rarity of who was in it, and every kind that has done it ("by"; one
##     from before that was kept has those of its best stamp, book.gd did()).
##     Pages earn nothing, and with the Seen Log off the book is not kept either.
##   - Tiers (design decision, 2026-10-07): Common, Rare, Epic, Legendary. The
##     everyday species are Common, and their Rare and Epic versions look
##     different (species.gd "versions"). Legendary is only for the special
##     visitors (unicorn, golden kitten), each in secret colour variants that
##     the Collection keeps as "species:legendary:variant".
##
## Time comes from `now()`, which a test can replace.

signal berries_changed(total: int)
signal gift_opened(index: int, berries: int, item: String)
signal welcome_back(berries: int)
signal early_gift(index: int, berries: int)
signal sighting(species: String, tier: String, first: bool)
signal rare_hour_changed(on: bool)
signal row_completed(species: String, berries: int)
signal bond_grew(species: String, level: int)

const SaveFile := preload("res://save_file.gd")
const Codes := preload("res://codes.gd")
const Species := preload("res://species.gd")

# main.full(): free can't buy or be given a full-only item (step 5). Unset
# (tests, tools): as full.
var full_fn := Callable()

const TIERS := ["common", "rare", "epic", "legendary"]
# Epic 0.7%: a medium player (4 focus h a day, 5 days) fills the 24 everyday
# slots in about four weeks (tools/economy_sim.py).
const BASE_ODDS := {"common": 0.952, "rare": 0.04, "epic": 0.007, "legendary": 0.001}
const LUCKY := ["rare", "epic", "legendary"]

const BERRIES_PER_MIN := 1.0
const DAILY_FULL_MIN := 300.0      # full rate for the first five hours a day
const DAILY_TAPER := 0.25
const FIRST_SESSION_BERRIES := 10
const GIFTS := [[25, 15, 0.10], [50, 30, 0.20], [90, 60, 0.35], [150, 90, 0.50]]   # minute, berries, item chance
const GIFT_PITY := 6
const Wear := preload("res://wear.gd")
const WELCOME_MIN_S := 5 * 60      # a break this long earns a welcome-back
const SESSION_END_S := 30 * 60     # a break this long ends the session
const WELCOME_BERRIES := 5
const LUCK_MAX := 3.0
const LUCK_FULL_MIN := 120.0
const LUCK_KEPT := 0.5             # of session luck kept across a long break
const NIGHT_S := 6 * 3600          # a break this long starts afresh
const SAVE_EVERY_S := 60.0
const SAVE_VERSION := 2            # 2: Uncommon folded into Common (four tiers)
# Game design rules (docs/v3-launch-plan.md, G1). Provisional numbers, tuned
# with tools/economy_sim.py in Phase 4.
const ROLL_EVERY_MIN := 5.5        # focus time banks one rarity roll per this many minutes
const ROLL_BANK_MAX := 6.0         # the most rolls that wait in the bank
const SPAWN_PRICE := 30            # berries for Spawn now (always rolls)
# The early gifts (D32): a new player's first berries for the Shop, paid for
# focus rather than for opening it, so the Shop is worth a look within the
# first session. [what counts, how much of it, berries]: "min" is focus
# minutes since the ladder began, "days" is days with EARLY_DAY_MIN of focus
# (any days, not in a row). 3,500 in all, as the one-off Shop gift they
# replace (D26, D28): 1,500 buys a large item or a handful of small ones,
# while showpieces (8,000) and perks (20,000) stay worth working towards.
const EARLY_GIFTS := [["min", 20.0, 1500], ["min", 60.0, 500], ["days", 2.0, 750], ["days", 3.0, 750]]
const EARLY_DAY_MIN := 20.0
const INFINITE_FLAG := "user://infinite_berries"   # the developer's own PC: berries never run out
const INFINITE := 999999
const MAX_TICK_S := 1.0            # the most one frame counts: a sleep or a stall is not focus
const FIRST_BONUS_ODDS := {"rare": 0.78, "epic": 0.20, "legendary": 0.02}
# Collection (economy design, section 8): first finds pay, more for rarer;
# meeting every tier a species can roll pays a row bonus and frames its card.
const FIRST_FIND := {"common": 5, "rare": 40, "epic": 100, "legendary": 300}
const ROW_BONUS := 500
# Bond (economy design, section 9): dressing, treats, dyes, presents and play
# build it per species; it never goes down. Level 1 says hello to the
# pointer, level 2 curls up beside it when it rests.
const BOND_LEVELS := [10, 30]

# Set from Settings (main.gd applies them).
var odds := BASE_ODDS.duplicate()  # Settings > World > Rarity > Odds, as fractions
var luck_enabled := true           # Settings > Desk > Rarer the longer you stay
var first_bonus_enabled := true    # Settings > World > Rarity > First arrival of the day
var seen_log_enabled := true       # Settings > App > Collection > Keep a Seen Log
var rare_hour_enabled := true
var rare_hour_start := 21          # local hour
var rare_hour_min := 60
var rare_hour_boost := 2.0

var save_path := "user://economy.json"
var read_only := false            # the save is from a newer version: never write over it
var now_fn := func() -> float: return Time.get_unix_time_from_system()

# Saved state.
var berries := 0
var lifetime_berries := 0
var session_min := 0.0             # focus minutes this session, for luck and gifts
var next_gift := 0
var day := ""                      # local date of the focus being counted
var day_focus_min := 0.0
var paid_first_session := false
var gifts_since_item := 0
var gift_items := []               # item ids found in gifts
var owned := []                    # item ids bought
var worn := {}                     # species -> [item ids it wears]
var dyes_owned := {}               # item -> [dye ids bought for it]
var dyed := {}                     # species -> {item: dye id}
var treats := []                   # species called next, in order
var props_out := {}                # showpiece id -> where it stands (0 left .. 1 right)
var bond := {}                     # species -> bond points
var collection := {}               # "species:tier" (and "species:legendary:variant") -> {"first": unix, "count": n}
var sightings := []                # rare and up: {"t": unix, "species", "tier"}
var away_since := 0.0
var first_bonus_day := ""          # local date the first-visitor bonus was used
var rolls_banked := 1.0            # rarity rolls earned by focus time, not yet used
var early_paid := []               # EARLY_GIFTS indices paid
var early_min := 0.0               # focus minutes since the ladder began, until it is done
var early_days := 0                # days with EARLY_DAY_MIN of focus
var early_day := ""                # the last day counted
var infinite := false             # infinite_flag exists: spending never lowers the count
var infinite_flag := INFINITE_FLAG  # the tests point this elsewhere, so the developer's own flag doesn't reach them
var v2_custom_seen := {}           # v2.0's Seen Log for custom critters, kept until they come back
var code_purses_paid := []         # codes ("key:kind:serial") whose creator berries are paid
var book := {}                     # Behaviour Book page id -> {"first": unix, "count": n, "best": points, "cast": [keys], "by": [kinds], "new": bool}

var codes = null                   # codes.gd: what this PC's codes unlock (main.gd sets it)
var _unknown := {}                 # keys of the save this version doesn't know, written back

var rng := RandomNumberGenerator.new()
var _frac := 0.0                   # berries not yet whole
var _save_in := SAVE_EVERY_S
var _rare_hour_was := false
var _rare_hour_check := 0.0


func now() -> float:
	return now_fn.call()


func _today() -> String:
	return Time.get_date_string_from_unix_time(int(now() + _utc_offset_s()))


static func _utc_offset_s() -> float:
	return Time.get_time_zone_from_system().get("bias", 0) * 60.0


# --- Focus time -----------------------------------------------------------------

func tick(delta: float, present: bool) -> void:
	# Called every frame. Only time present counts.
	delta = minf(delta, MAX_TICK_S)
	_save_in -= delta
	if _save_in <= 0.0:
		_save_in = SAVE_EVERY_S
		save()
	_rare_hour_check -= delta
	if _rare_hour_check <= 0.0:
		_rare_hour_check = 1.0
		var on := in_rare_hour()
		if on != _rare_hour_was:
			_rare_hour_was = on
			rare_hour_changed.emit(on)
	if not present:
		return
	_roll_day()
	if not paid_first_session:
		paid_first_session = true
		_earn(FIRST_SESSION_BERRIES)
	var mins := delta / 60.0
	rolls_banked = minf(ROLL_BANK_MAX, rolls_banked + mins / ROLL_EVERY_MIN)
	var rate := BERRIES_PER_MIN if day_focus_min < DAILY_FULL_MIN else BERRIES_PER_MIN * DAILY_TAPER
	day_focus_min += mins
	session_min += mins if day_focus_min < DAILY_FULL_MIN else mins * DAILY_TAPER
	_frac += rate * mins
	if _frac >= 1.0:
		var whole := int(_frac)
		_frac -= whole
		_earn(whole)
	while next_gift < GIFTS.size() and session_min >= GIFTS[next_gift][0]:
		_open_gift(next_gift)
		next_gift += 1
		save()   # now, not within the minute: see main.gd _announce. After the count, or it could be given twice
	if not early_done():
		early_min += mins
		if day_focus_min >= EARLY_DAY_MIN and early_day != day:
			early_day = day
			early_days += 1
		for i in EARLY_GIFTS.size():
			if not i in early_paid and _early_due(i):
				pay_early(i)


func _roll_day() -> void:
	var today := _today()
	if today != day:
		# A new day's allowances. The session itself carries on: it ends
		# only with a break (see came_back).
		day = today
		day_focus_min = 0.0
		paid_first_session = false


func went_away() -> void:
	away_since = now()


func came_back(idle_before_s: float) -> void:
	# `idle_before_s`: the idle time already gone when the user was marked
	# away, so the break is measured from the last real input.
	if away_since <= 0.0:
		return
	var gap := now() - away_since + idle_before_s
	away_since = 0.0
	if gap >= NIGHT_S:
		session_min = 0.0
		next_gift = 0
	elif gap >= SESSION_END_S:
		session_min *= LUCK_KEPT
		next_gift = 0
		while next_gift < GIFTS.size() and session_min >= GIFTS[next_gift][0]:
			next_gift += 1   # gifts already passed are not given twice
	elif gap >= WELCOME_MIN_S:
		_earn(WELCOME_BERRIES)
		welcome_back.emit(WELCOME_BERRIES)


# --- Luck and rarity -------------------------------------------------------------

func luck() -> float:
	if not luck_enabled:
		return 1.0
	var f := clampf(session_min / LUCK_FULL_MIN, 0.0, 1.0)
	f = 1.0 - (1.0 - f) * (1.0 - f)   # most of the gain in the first hour
	return 1.0 + (LUCK_MAX - 1.0) * f


func _local_minute() -> int:
	# Minutes since local midnight.
	var t := int(now() + _utc_offset_s())
	return int(posmod(t, 86400) / 60)


func in_rare_hour() -> bool:
	if not rare_hour_enabled:
		return false
	var start := rare_hour_start * 60
	return posmod(_local_minute() - start, 1440) < rare_hour_min


func rare_hour_ends() -> String:
	# "22:00", for the toast.
	var end := (rare_hour_start * 60 + rare_hour_min) % 1440
	return "%02d:%02d" % [end / 60, end % 60]


func take_roll() -> bool:
	# An arriving critter takes a banked roll if there is one; without one it
	# comes as a Common (game design rules, rule 1).
	if rolls_banked < 1.0:
		return false
	rolls_banked -= 1.0
	return true


func pay_spawn() -> bool:
	# Spawn now costs berries (rule 2). False when there are not enough.
	if berries < SPAWN_PRICE:
		return false
	berries -= SPAWN_PRICE
	_top_up()
	berries_changed.emit(berries)
	save()
	return true


const NEW_FACES := 4

func new_faces(weights: Dictionary) -> Dictionary:
	# Who may come next, of these: until NEW_FACES everyday kinds have been
	# met, only the ones that have not. By plain luck a new player got three
	# turtles in fifteen minutes, and took that for the whole game. How rare
	# each one is was rolled before this and is left alone. With the Seen Log
	# off nobody knows who has been, so it is luck again.
	if not seen_log_enabled:
		return weights
	var met := {}
	for key in collection:
		var sp: String = str(key).get_slice(":", 0)
		if Species.DATA.has(sp) and not Species.is_special(sp):
			met[sp] = true
	var fresh := {}
	for sp in weights:
		if not met.has(sp):
			fresh[sp] = weights[sp]
	return weights if met.size() >= NEW_FACES or fresh.is_empty() else fresh


func pick_species(tier: String, weights: Dictionary) -> String:
	# Which species arrives, once its tier is rolled (rule 3): a Common
	# follows each species' "visits" weight; a Rare or better is any of them,
	# evenly, so the weights cannot aim the rolls at one Collection row.
	if weights.is_empty():
		return ""
	var keys := weights.keys()
	if tier != "common":
		return keys[rng.randi() % keys.size()]
	var total := 0.0
	for k in keys:
		total += float(weights[k])
	var r := rng.randf() * total
	for k in keys:
		r -= float(weights[k])
		if r <= 0.0:
			return k
	return keys[-1]


func roll_arrival(max_tier := "legendary", min_tier := "common", luck_mult := 1.0) -> Array:
	# A visitor's tier, and whether it was the day's first-visitor bonus.
	_roll_day()
	var lo := TIERS.find(min_tier)
	if first_bonus_enabled and first_bonus_day != day:
		first_bonus_day = day
		var r := rng.randf()
		var acc := 0.0
		var tier := "legendary"
		for t in FIRST_BONUS_ODDS:
			acc += FIRST_BONUS_ODDS[t]
			if r < acc:
				tier = t
				break
		if TIERS.find(tier) > TIERS.find(max_tier):
			tier = max_tier
		return [tier, true]
	var t := roll_tier(max_tier, luck_mult)
	if TIERS.find(t) < lo:
		t = min_tier
	return [t, false]


func roll_tier(max_tier := "legendary", luck_mult := 1.0) -> String:
	var lk := luck() * (rare_hour_boost if in_rare_hour() else 1.0) * luck_mult
	var p := {}
	var rest := 0.0
	for t in TIERS:
		if t == "common":
			continue
		p[t] = odds.get(t, 0.0) * (lk if t in LUCKY else 1.0)
		rest += p[t]
	p["common"] = maxf(0.0, 1.0 - rest)
	var r := rng.randf()
	var acc := 0.0
	var tier := "common"
	for t in TIERS:
		acc += p[t]
		if r < acc:
			tier = t
			break
	if TIERS.find(tier) > TIERS.find(max_tier):
		tier = max_tier
	return tier


func record_sighting(species: String, tier: String, variant := "") -> bool:
	# Returns whether this species and tier (or, for a Legendary visitor, this
	# colour variant) is a first find. With the Seen Log off nothing is kept.
	if not seen_log_enabled:
		sighting.emit(species, tier, false)
		return false
	var key := "%s:%s" % [species, tier]
	var first := not collection.has(key)
	if first:
		collection[key] = {"first": int(now()), "count": 0}
	collection[key]["count"] += 1
	if variant != "":
		var vkey := "%s:%s:%s" % [species, tier, variant]
		if not collection.has(vkey):
			collection[vkey] = {"first": int(now()), "count": 0}
			first = true
		collection[vkey]["count"] += 1
	if first:
		_earn(FIRST_FIND.get(tier, 0))
	if tier in LUCKY:
		sightings.append({"t": int(now()), "species": species, "tier": tier, "variant": variant})
	sighting.emit(species, tier, first)
	if first and row_complete(species):
		_earn(ROW_BONUS)
		row_completed.emit(species, ROW_BONUS)
	return first


func record_page(page: String, cast: Array, points: int) -> String:
	# A page of the Behaviour Book seen to its end, by these critters (book.gd
	# cast keys) scoring these points. Returns "first" for a page not seen
	# before, "better" for a better sighting than its best so far, "who" for
	# a kind that had not done it yet, else "".
	# Nothing is earned. With the Seen Log off nothing is kept.
	if not seen_log_enabled or page == "":
		return ""
	var how := ""
	if not book.has(page):
		book[page] = {"first": int(now()), "count": 0, "best": points, "cast": cast.duplicate(), "new": true}
		how = "first"
	var e: Dictionary = book[page]
	e["count"] = int(e.get("count", 0)) + 1
	var by: Array = e.get_or_add("by", [])
	for k in e.get("cast", []) + cast:   # those of the stamp first: it may be from before "by" was kept
		var kind := str(k).get_slice(":", 0)
		if not kind in by:
			by.append(kind)
			if how == "" and not e.get("cast", []).any(func(x): return str(x).get_slice(":", 0) == kind):
				how = "who"
	if how != "first" and points > int(e.get("best", 0)):
		e["best"] = points
		e["best_at"] = int(now())   # the day on its stamp; not there while the first sighting is the best
		e["cast"] = cast.duplicate()
		e["new"] = true
		how = "better"
	return how


func book_new() -> Array:
	# The pages found or bettered since the player last looked at the book.
	return book.keys().filter(func(k): return book[k].get("new", false) == true)


func book_looked() -> void:
	# The player has looked at the book: nothing in it is new any more.
	for k in book:
		book[k]["new"] = false


var row_caps := {}                 # species -> its top tier (main.gd fills it from species.gd)
var row_variants := {}             # Legendary visitor -> its colour variants (main.gd)


func bond_level(species: String) -> int:
	var pts := int(bond.get(species, 0))
	var lv := 0
	for t in BOND_LEVELS:
		if pts >= t:
			lv += 1
	return lv


func add_bond(species: String, points: int) -> void:
	var before := bond_level(species)
	bond[species] = int(bond.get(species, 0)) + points
	var after := bond_level(species)
	if after > before:
		bond_grew.emit(species, after)


func row_complete(species: String) -> bool:
	# An everyday species: its Common, Rare and Epic met. A Legendary visitor:
	# every colour variant met.
	if row_variants.has(species):
		for v in row_variants[species]:
			if not collection.has("%s:legendary:%s" % [species, v]):
				return false
		return true
	var cap: String = row_caps.get(species, "epic")
	for i in TIERS.find(cap) + 1:
		if not collection.has("%s:%s" % [species, TIERS[i]]):
			return false
	return true


static func _merge_find(into: Dictionary, key: String, old: Dictionary) -> void:
	if not into.has(key):
		into[key] = {"first": int(old.get("first", 0)), "count": 0}
	into[key]["first"] = mini(int(into[key]["first"]), int(old.get("first", into[key]["first"])))
	into[key]["count"] = int(into[key]["count"]) + int(old.get("count", 0))


func fold_old_tiers() -> void:
	# Saves from before four tiers (2026-10-07): an Uncommon find counts as
	# Common, and an everyday critter's Legendary (there are none now) as its
	# Epic. Needs row_caps, so main.gd calls it after filling them. A critter
	# this version has never heard of came with a later one: its finds are left
	# as they are (3.5 made every one of the dragon's a single "dragon:epic").
	var out := {}
	for key in collection:
		var parts: PackedStringArray = str(key).split(":")
		var tier: String = parts[1] if parts.size() > 1 else ""
		var nk: String = key
		if tier == "uncommon":
			nk = "%s:common" % parts[0]
		elif tier == "legendary" and not row_variants.has(parts[0]) and row_caps.get(parts[0], "legendary") != "legendary":
			nk = "%s:epic" % parts[0]
		_merge_find(out, nk, collection[key])
	if out.size() != collection.size() or out.keys() != collection.keys():
		collection = out
		save()


func import_v2_seen(seen: Dictionary) -> void:
	# v2.0's Seen Log ({species: {tier: count}}) into the Collection, so an
	# upgrade keeps what was met. When is not known; today stands in.
	for name in seen:
		if str(name).begins_with("custom:"):
			v2_custom_seen[name] = seen[name]   # for when custom critters come back
			continue
		var id: String = "duckling" if name == "duck" else str(name)
		var met: Dictionary = SaveFile.fit(seen[name], {"": 0.0}, {})
		for tier in met:
			if not tier in TIERS and tier != "uncommon":
				continue   # (an Uncommon is folded into Common by fold_old_tiers)
			var key := "%s:%s" % [id, tier]
			if not collection.has(key):
				collection[key] = {"first": int(now()), "count": 0}
			collection[key]["count"] += int(met[tier])
	save()


func roll_brought_item(tier: String, species: String) -> String:
	# Whether an arriving critter wears a present, and which (wear.gd
	# BRING_CHANCE): rarer critters are likelier to; cheaper items are
	# likelier to be the one. "" for nothing.
	if rng.randf() >= Wear.BRING_CHANCE.get(tier, 0.0):
		return ""
	var ids := []
	var weights := []
	var total := 0.0
	for id in Wear.ITEMS:
		if not Wear.fits(id, species) or not Wear.unlocked(id, collection) or Codes.pack_of(id) != "" or not sold(id):
			continue   # (a pack item has no price to weigh by, and is never given)
		var w := pow(50.0 / float(Wear.price(id)), Wear.BRING_PRICE_POWER)
		ids.append(id)
		weights.append(w)
		total += w
	if ids.is_empty():
		return ""
	var r := rng.randf() * total
	for i in ids.size():
		r -= weights[i]
		if r <= 0.0:
			return ids[i]
	return ids[-1]


func receive_brought(item: String) -> bool:
	# A present brought by a visitor: free if not owned already.
	if owns(item):
		return false
	gift_items.append(item)
	save()
	return true


func start_over() -> void:
	# Settings > App > Start over: everything as on a first run. The old
	# save is kept beside the new one, in case it was a mistake. v2.0's custom
	# sightings stay: they are not this game's progress.
	if FileAccess.file_exists(save_path):
		DirAccess.copy_absolute(save_path, save_path + ".before-start-over")
	var keep := v2_custom_seen
	from_dict({})
	v2_custom_seen = keep
	read_only = false
	berries_changed.emit(berries)
	save()


# --- Berries, gifts, the shop ------------------------------------------------------

func _top_up() -> void:
	if infinite:
		berries = maxi(berries, INFINITE)


func early_done() -> bool:
	return early_paid.size() >= EARLY_GIFTS.size()


func _early_due(i: int) -> bool:
	var g: Array = EARLY_GIFTS[i]
	return (early_min if g[0] == "min" else float(early_days)) >= g[1]


func pay_early(i: int) -> void:
	# Each once, saved at once so a crash cannot pay it again.
	if i in early_paid:
		return
	early_paid.append(i)
	_earn(EARLY_GIFTS[i][2])
	save()
	early_gift.emit(i, EARLY_GIFTS[i][2])


func early_next() -> Array:
	# The next early gift that focus today can reach, for the tray: [minutes
	# to go, 0..1 progress], or [] if there is none.
	var best := []
	var today := _today()
	var today_min := day_focus_min if day == today else 0.0   # day moves on at the next tick
	for i in EARLY_GIFTS.size():
		if i in early_paid:
			continue
		var g: Array = EARLY_GIFTS[i]
		var left := -1.0
		var span := 1.0
		if g[0] == "min":
			left = g[1] - early_min
			span = g[1]
		elif early_day != today and early_days + 1 >= int(g[1]):
			left = EARLY_DAY_MIN - today_min   # today would be the day that counts
			span = EARLY_DAY_MIN
		if left >= 0.0 and (best.is_empty() or left < best[0]):
			best = [left, clampf(1.0 - left / span, 0.0, 1.0)]
	return best


const TAIL_NIP := 20               # berries when one dragon nips the other's tail (dragon_pairs.gd): very rare


func tail_nip() -> int:
	_earn(TAIL_NIP)
	return TAIL_NIP


func _earn(n: int) -> void:
	berries += n
	lifetime_berries += n
	berries_changed.emit(berries)


func _open_gift(index: int) -> void:
	var g: Array = GIFTS[index]
	var item := ""
	gifts_since_item += 1
	if rng.randf() < g[2] or gifts_since_item >= GIFT_PITY:
		# A piece of clothing not yet owned, small or medium; when every one
		# is owned the gift is berries only.
		var pool := []
		for id in Wear.ITEMS:
			if Wear.ITEMS[id][2] in ["small", "medium"] and not owns(id) and Wear.unlocked(id, collection) and sold(id):
				pool.append(id)
		if not pool.is_empty():
			item = pool[rng.randi_range(0, pool.size() - 1)]
			gift_items.append(item)
		gifts_since_item = 0
	_earn(g[1])
	gift_opened.emit(index, g[1], item)


func gift_progress() -> float:
	# 0..1 towards the next gift, for the progress ring. The first ring starts
	# a quarter full (endowed progress).
	if next_gift >= GIFTS.size():
		return 1.0
	var from: float = 0.0 if next_gift == 0 else GIFTS[next_gift - 1][0]
	var to: float = GIFTS[next_gift][0]
	var p := clampf((session_min - from) / (to - from), 0.0, 1.0)
	return 0.25 + 0.75 * p if next_gift == 0 else p


func owns(item: String) -> bool:
	# Clothes and showpieces: bought, found, or in a pack this PC's codes give.
	return item in owned or item in gift_items or (codes != null and codes.owns(item))


func outfit(species: String) -> Array:
	# What a species wears, without anything this PC no longer owns (a pack
	# whose code is gone): the id stays in `worn`, so owning it again brings
	# it back.
	return worn.get(species, []).filter(func(i): return owns(i))


func set_worn(species: String, items: Array) -> void:
	var before: Array = worn.get(species, [])
	worn[species] = Wear.ordered(items.filter(func(i): return owns(i)))
	for id in worn[species]:
		if not id in before:
			add_bond(species, 3)   # dressing them up
	save()


func owns_dye(item: String, dye: String) -> bool:
	# A pack's dye colours any item.
	return dye in dyes_owned.get(item, []) or (codes != null and codes.owns_dye(dye))


func buy_dye(item: String, dye: String) -> bool:
	# A colour for an item already owned, bought once.
	if not owns(item) or owns_dye(item, dye) or berries < Wear.DYE_PRICE or Codes.pack_of(dye) != "":
		return false
	berries -= Wear.DYE_PRICE
	if not dyes_owned.has(item):
		dyes_owned[item] = []
	dyes_owned[item].append(dye)
	_top_up()
	berries_changed.emit(berries)
	save()
	return true


func set_dye(species: String, item: String, dye: String) -> void:
	# "" puts the item back in its own colour.
	if not dyed.has(species):
		dyed[species] = {}
	if dye == "":
		dyed[species].erase(item)
	elif owns_dye(item, dye):
		dyed[species][item] = dye
		add_bond(species, 1)
	save()


func next_treat(can_come: Callable) -> String:
	# The critter the next visit was bought for, "" if none can come now. It
	# stays bought until it has come (treat_came): one switched off since waits.
	for sp in treats:
		if can_come.call(sp):
			return sp
	return ""


func treat_came(species: String) -> void:
	treats.erase(species)   # the first of them
	save()


func buy_treat(species: String) -> bool:
	# Calls that species on the next visit. Repeatable. Not a full-only kind's
	# for free (step 5).
	if berries < Wear.TREAT_PRICE or (Species.full_only(species) and full_fn.is_valid() and not full_fn.call()):
		return false
	berries -= Wear.TREAT_PRICE
	treats.append(species)
	add_bond(species, 2)
	_top_up()
	berries_changed.emit(berries)
	save()
	return true


func sold(item: String) -> bool:
	# On sale to this edition: free never gets a full-only item.
	return not Wear.full_only(item) or not full_fn.is_valid() or bool(full_fn.call())


func buy(item: String, price: int) -> bool:
	# Never a pack's thing: its price of 0 doesn't mean free.
	if owns(item) or berries < price or Codes.pack_of(item) != "" or not sold(item):
		return false
	berries -= price
	owned.append(item)
	_top_up()
	berries_changed.emit(berries)
	save()
	return true


func pay_purses(purses: Dictionary) -> int:
	# A creator code's berries ({"key:kind:serial": berries}, codes.purses()),
	# each once, saved with the berries so a crash can't pay twice or lose
	# them. Returns how many were paid now.
	var paid := 0
	for id in purses:
		if not id in code_purses_paid:
			code_purses_paid.append(id)
			paid += int(purses[id])
	if paid > 0:
		_earn(paid)
		save()
	return paid


# --- Saving -----------------------------------------------------------------------

func to_dict() -> Dictionary:
	# Keys from a later version first, so they survive a run of this one.
	return _unknown.merged({"version": SAVE_VERSION, "berries": berries, "lifetime_berries": lifetime_berries,
		"session_min": session_min, "next_gift": next_gift, "day": day, "day_focus_min": day_focus_min,
		"paid_first_session": paid_first_session, "gifts_since_item": gifts_since_item,
		"gift_items": gift_items, "owned": owned, "collection": collection, "sightings": sightings,
		"first_bonus_day": first_bonus_day, "worn": worn, "dyes_owned": dyes_owned, "dyed": dyed,
		"treats": treats, "props_out": props_out, "bond": bond, "v2_custom_seen": v2_custom_seen,
		"early_paid": early_paid, "early_min": early_min, "early_days": early_days, "early_day": early_day,
		"rolls_banked": rolls_banked, "code_purses_paid": code_purses_paid, "book": book, "saved_at": int(now())}, true)


func save() -> void:
	# save_file.gd keeps the last good copy and never writes over a damaged one.
	if read_only:
		return
	SaveFile.write(save_path, to_dict())


func load_save() -> void:
	# Starting inside Rare Hour is not its start: the tray shows it, no toast.
	_rare_hour_was = in_rare_hour()
	var d = SaveFile.read(save_path)
	if d != null:
		from_dict(d)
	infinite = FileAccess.file_exists(infinite_flag)
	_top_up()


func from_dict(d: Dictionary) -> void:
	# The saved state. Anything missing or of the wrong kind starts as new, and
	# costs nothing beside it: an error here ends the function, and the next
	# save would write all it had not come to yet as empty, over the player's.
	if int(_num(d, "version", SAVE_VERSION)) > SAVE_VERSION:
		read_only = true
		push_warning("economy: the save is from a newer version; playing without saving")
	berries = maxi(0, int(_num(d, "berries", 0)))
	lifetime_berries = int(_num(d, "lifetime_berries", berries))
	session_min = maxf(0.0, _num(d, "session_min", 0.0))
	next_gift = clampi(int(_num(d, "next_gift", 0)), 0, GIFTS.size())
	day = str(d.get("day", ""))
	day_focus_min = maxf(0.0, _num(d, "day_focus_min", 0.0))
	paid_first_session = _typed(d, "paid_first_session", false)
	gifts_since_item = clampi(int(_num(d, "gifts_since_item", 0)), 0, GIFT_PITY)
	gift_items = SaveFile.fit(d.get("gift_items"), [""], [])
	owned = SaveFile.fit(d.get("owned"), [""], [])
	collection = {}
	for k in _typed(d, "collection", {}):
		# A find whose count or date is damaged is still a find.
		var find: Dictionary = _typed(d["collection"], k, {})
		collection[k] = find.merged({"first": int(_num(find, "first", 0)), "count": maxi(1, int(_num(find, "count", 1)))}, true)
	sightings = SaveFile.fit(d.get("sightings"), [{}], []).filter(func(x): return str(x.get("tier")) in TIERS and _typed(x, "species", "") != "")
	for x in sightings:
		x["variant"] = _typed(x, "variant", "")
		x["t"] = _num(x, "t", _num(d, "saved_at", now()))
	first_bonus_day = str(d.get("first_bonus_day", ""))
	worn = SaveFile.fit(d.get("worn"), {"": [""]}, {})
	dyes_owned = SaveFile.fit(d.get("dyes_owned"), {"": [""]}, {})
	dyed = SaveFile.fit(d.get("dyed"), {"": {"": ""}}, {})
	treats = SaveFile.fit(d.get("treats"), [""], [])
	props_out = _typed(d, "props_out", {})   # (prop.gd place_of reads any place)
	bond = SaveFile.fit(d.get("bond"), {"": 0.0}, {})
	v2_custom_seen = _typed(d, "v2_custom_seen", {})
	early_paid = SaveFile.fit(d.get("early_paid"), [0.0], []).map(func(x): return int(x))
	early_min = maxf(0.0, _num(d, "early_min", 0.0))
	early_days = maxi(0, int(_num(d, "early_days", 0.0)))
	early_day = str(d.get("early_day", ""))
	if _typed(d, "shop_gift_given", false) and not d.has("early_paid"):
		# 3.1.0's one-off Shop gift was the whole ladder's worth: none again.
		early_paid = range(EARLY_GIFTS.size())
	rolls_banked = clampf(_num(d, "rolls_banked", 1.0), 0.0, ROLL_BANK_MAX)
	code_purses_paid = _typed(d, "code_purses_paid", []).map(func(x): return str(x))
	book = {}
	for k in _typed(d, "book", {}):
		var e = d["book"][k]
		if typeof(e) == TYPE_DICTIONARY:   # a page this version has no table for is kept as it is
			for n in ["first", "count", "best"]:
				e[n] = maxi(0, int(_num(e, n, 0.0)))
			e["count"] = maxi(1, e["count"])
			e["cast"] = _typed(e, "cast", []).map(func(x): return str(x)).filter(func(x): return x.get_slice(":", 0) != "")
			if e.has("by"):
				e["by"] = _typed(e, "by", []).map(func(x): return str(x)).filter(func(x): return x != "")
			e["new"] = _typed(e, "new", false)
			book[str(k)] = e
	_unknown = {}
	var known := to_dict()
	for k in d:
		if not known.has(k) and k != "shop_gift_given":   # (3.1.0's, folded into early_paid)
			_unknown[k] = d[k]
	_frac = 0.0
	# A long gap since the last save is a long break. A save from a day or more
	# ahead means the clock is wrong (years behind, with a dead clock battery,
	# until Windows sets it right): how long it was is not known, so it counts
	# as a night. Taken for no break, the session never ended, and the day's
	# gifts did not start again. Hours behind is a PC that also runs Linux.
	var gap := now() - _num(d, "saved_at", now())
	if gap <= -86400.0:
		gap = NIGHT_S
	if gap >= SESSION_END_S:
		away_since = now() - gap
		came_back(0.0)


static func _num(d: Dictionary, key: String, fallback: float) -> float:
	# A number from the save, or the fallback if it is missing or not a number.
	return float(SaveFile.fit(d.get(key), 0.0, fallback))


static func _typed(d: Dictionary, key: String, fallback: Variant) -> Variant:
	# A list or table from the save, or the fallback if it is the wrong kind.
	var v = d.get(key)
	return v if typeof(v) == typeof(fallback) else fallback
