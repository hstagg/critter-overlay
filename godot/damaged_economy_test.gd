extends SceneTree
## The economy save with any one value in it damaged (test_data/damage.gd):
## nothing else in it is lost, and the game uses it without an error.
##
## A save with "paid_first_session" as a text, a number, a list or a table
## stopped loading there: the clothes, the Collection and the bonds after it
## started empty, and the next save, within a minute, wrote that over the
## player's own. One wrong thing inside a list or a table raised an error
## wherever it was used (found 2026-12-25).
## Run: godot --headless --path godot --script res://damaged_economy_test.gd

const Damage := preload("res://test_data/damage.gd")
const Economy := preload("res://economy.gd")
const Species := preload("res://species.gd")
const Prop := preload("res://prop.gd")
const Collection := preload("res://gui/collection.gd")
const NOW := 1700000100.0

const GOOD := {"version": 2, "berries": 1234, "lifetime_berries": 5000, "session_min": 42.5, "next_gift": 2, "day": "2026-12-24",
	"day_focus_min": 55.0, "paid_first_session": true, "gifts_since_item": 1, "gift_items": ["scarf"], "owned": ["wizard_hat", "bed_round"],
	"collection": {"kitten:common": {"first": 1700000000, "count": 12}, "kitten:rare": {"first": 1700000001, "count": 2},
		"rabbit:common": {"first": 1700000002, "count": 3}, "unicorn:legendary": {"first": 1700000005, "count": 1}},
	"sightings": [{"t": 1700000001, "species": "kitten", "tier": "rare", "variant": ""}], "first_bonus_day": "2026-12-24",
	"worn": {"kitten": ["wizard_hat"], "rabbit": ["scarf"]}, "dyes_owned": {"scarf": ["berry"]}, "dyed": {"rabbit": {"scarf": "berry"}},
	"treats": ["kitten"], "props_out": {"bed_round": {"x": 0.4, "y": 1.0}}, "bond": {"kitten": 14, "rabbit": 3},
	"v2_custom_seen": {"custom:x": {"rare": 1}}, "early_paid": [0, 1], "early_min": 66.0, "early_days": 1, "early_day": "2026-12-23",
	"rolls_banked": 1.5, "code_purses_paid": ["1:2:33"], "saved_at": 1700000000, "from_later": {"a": [1, 2]}}

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func loaded(d: Dictionary) -> Node:
	var e := Economy.new()
	e.now_fn = func() -> float: return NOW
	e.save_path = OS.get_temp_dir().path_join("critter_damaged_economy.json")
	e.from_dict(d)
	return e


func _init() -> void:
	var good: Dictionary = JSON.parse_string(JSON.stringify(GOOD))
	var e := loaded(good.duplicate(true))
	var want: Dictionary = JSON.parse_string(JSON.stringify(e.to_dict()))
	e.free()
	var same := good.keys().filter(func(k): return want.get(k) != good[k] and k != "saved_at")
	check(same.is_empty(), "a good save comes back as it was: not %s" % [same])

	var damage := Damage.new()
	damage.each(good, func(d: Dictionary, top: String, case: String):
		var x := loaded(d)
		var got: Dictionary = JSON.parse_string(JSON.stringify(x.to_dict()))
		for k in want:
			if top == "saved_at" and k in ["session_min", "next_gift"]:
				continue   # a date far ahead is a clock that was wrong: it counts as a night away (from_dict)
			if k != top and got.get(k) != want[k] and not (k == "lifetime_berries" and top == "berries"):
				damage.fault("%s is lost" % k, case)
		if x.berries < 0 or x.session_min < 0.0 or x.day_focus_min < 0.0 or x.gifts_since_item < 0 or x.next_gift < 0:
			damage.fault("a count below 0", case)
		x.read_only = true   # nothing written while it is used
		use(x)
		x.free())
	check(damage.faults.is_empty(), "any one value damaged: %s" % damage.summary())

	# What is wrong inside a list or a table is all that goes.
	e = loaded({"owned": ["scarf", null, 7], "worn": {"kitten": ["scarf", []], "rabbit": "scarf"}, "bond": {"kitten": 14, "rabbit": "lots"},
		"collection": {"kitten:rare": null, "kitten:common": {"count": "x", "first": 5}}, "shop_gift_given": "yes",
		"sightings": [null, {"t": "x", "species": "kitten", "tier": "rare", "variant": 5}, {"t": 1, "species": "kitten", "tier": "abc"}]})
	check(e.owned == ["scarf"] and e.worn == {"kitten": ["scarf"]} and e.bond == {"kitten": 14.0}, "the rest of a list or a table is kept")
	check(e.collection == {"kitten:rare": {"first": 0, "count": 1}, "kitten:common": {"first": 5, "count": 1}}, "a find with a damaged count is still a find")
	check(e.sightings == [{"t": NOW, "species": "kitten", "tier": "rare", "variant": ""}], "and so is a sighting, unless it can't be shown")
	e.free()
	check(Prop.place_of({"x": null, "y": 9e9}) == {"x": 0.5, "y": 1.0} and Prop.place_of(0.2) == {"x": 0.2, "y": 1.0}, "a showpiece is never put off the screen")

	print("DAMAGED ECONOMY TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)


func use(e: Node) -> void:
	# What the game does with it: start-up, a minute at the desk, the Shop.
	for sp in Species.DATA:
		e.row_caps[sp] = Species.DATA[sp].get("rarity_max", "epic")
	e.row_variants = {"unicorn": ["rose", "sky"]}
	e.fold_old_tiers()
	e.pay_purses({"9:9:9": 5})
	e.tick(0.5, true)
	e.gift_progress()
	e.early_next()
	e.roll_arrival()
	for id in e.props_out:
		Prop.place_of(e.props_out[id])
	for s in e.sightings:
		Collection.critter_name(s.species, s.tier)
	for sp in ["kitten", "rabbit"]:
		e.outfit(sp)
		e.record_sighting(sp, "common")
		e.row_complete(sp)
		e.set_worn(sp, ["scarf"])
		e.set_dye(sp, "scarf", "berry")
		e.set_dye(sp, "scarf", "")
	e.record_sighting("unicorn", "legendary", "rose")
	e.berries = 100000
	e.buy_dye("scarf", "mint")
	e.buy_treat("kitten")
	e.buy("beanie", 10)
	e.roll_brought_item("epic", "kitten")
	e._open_gift(1)
	e.went_away()
	e.came_back(4000.0)
