extends SceneTree
## Headless checks for economy.gd on a fake clock.
## Run: godot --headless --path godot --script res://economy_test.gd

const Economy := preload("res://economy.gd")
const Book := preload("res://book.gd")
const Wear := preload("res://wear.gd")
const Codes := preload("res://codes.gd")
const Species := preload("res://species.gd")
const Admin := preload("res://admin.gd")   # the test key and its codes

var clock := 0.0
var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func fresh(path: String) -> Node:
	var e = Economy.new()
	e.save_path = path
	e.infinite_flag = "user://economy_test_no_infinite_flag"   # not the developer's own flag
	e.now_fn = func() -> float: return clock
	e.rng.seed = 7
	return e


func work(e, minutes: float, step := 1.0) -> void:
	var s := 0.0
	while s < minutes * 60.0:
		e.tick(step, true)
		clock += step
		s += step


func away(e, minutes: float) -> void:
	# Idle for the presence layer's three minutes, then marked away.
	clock += 180.0
	e.went_away()
	clock += minutes * 60.0 - 180.0
	e.came_back(180.0)


func _init() -> void:
	var dir := OS.get_temp_dir().path_join("critter_economy_test")
	DirAccess.make_dir_recursive_absolute(dir)
	var path := dir.path_join("economy.json")
	# Every file from a run before, the .bak and .tmp copies too, or a load
	# would fall back to them (save_file.gd).
	for n in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(n))
	clock = 1_790_000_000.0 + 8 * 3600.0 + 31600.0   # 08:00 BST, Tue 22 Sep 2026

	# --- First session: bonus, rate, gifts, luck curve.
	var e = fresh(path)
	var gifts := []
	e.gift_opened.connect(func(i, b, item): gifts.append([i, b, item]))
	check(is_equal_approx(e.luck(), 1.0), "luck starts at 1.0")
	check(is_equal_approx(e.gift_progress(), 0.25), "first gift ring starts a quarter full")
	work(e, 25.0 + 1.0 / 60.0)
	check(gifts.size() == 1 and gifts[0][0] == 0, "first gift at 25 min (got %s)" % [gifts])
	check(e.berries >= 10 + 25 + 15 - 1, "berries after 25 min: bonus + rate + gift (got %d)" % e.berries)
	var l25: float = e.luck()
	work(e, 35.0)
	var l60: float = e.luck()
	work(e, 60.0)
	var l120: float = e.luck()
	check(l25 > 1.0 and l60 > l25 and l120 > l60, "luck rises: %.2f %.2f %.2f" % [l25, l60, l120])
	check(is_equal_approx(l120, 3.0), "luck reaches 3.0 at two hours (got %.2f)" % l120)
	check(l60 - 1.0 > (l120 - 1.0) * 0.7, "most of the luck comes in the first hour")
	check(gifts.size() == 3, "gifts at 25, 50 and 90 min by two hours (got %d)" % gifts.size())

	# --- Short break: no session loss, a welcome-back.
	var welcomed := [0]
	e.welcome_back.connect(func(b): welcomed[0] += b)
	var before_luck: float = e.luck()
	var before_berries: int = e.berries
	away(e, 10.0)
	check(is_equal_approx(e.luck(), before_luck), "a 10 min break keeps luck")
	check(welcomed[0] == 5 and e.berries == before_berries + 5, "a 10 min break pays a welcome-back")
	away(e, 3.5)
	check(welcomed[0] == 5, "a break under 5 min is not paid")

	# --- Long break: luck halved, never zeroed; gifts not repeated.
	var session_before: float = e.session_min
	away(e, 45.0)
	check(is_equal_approx(e.session_min, session_before * 0.5), "a 45 min break halves session luck time")
	check(e.luck() > 1.0, "luck after a long break is above the floor")
	var n_gifts := gifts.size()
	work(e, 5.0)
	check(gifts.size() == n_gifts, "no gift repeated straight after a long break")

	# --- Daily taper after five hours.
	var b0: int = e.berries
	work(e, 300.0 - e.day_focus_min + 60.0)   # past five hours, then an hour more
	var b1: int = e.berries
	work(e, 60.0)
	var tapered: int = e.berries - b1
	check(tapered <= 20, "an hour past five hours earns about a quarter (got %d, plus any gift)" % tapered)

	# --- Rarity: base odds at luck 1, caps.
	var r = fresh(path + ".r")
	r.rare_hour_enabled = false   # Rare Hour is checked on its own below
	var counts := {"common": 0, "rare": 0, "epic": 0, "legendary": 0}
	for i in 200000:
		counts[r.roll_tier()] += 1
	check(absf(counts["rare"] / 200000.0 - 0.04) < 0.004, "rare near 4%% at luck 1 (got %.4f)" % (counts["rare"] / 200000.0))
	check(absf(counts["epic"] / 200000.0 - 0.007) < 0.002, "epic near 0.7%% (got %.4f)" % (counts["epic"] / 200000.0))
	check(absf(counts["common"] / 200000.0 - 0.95) < 0.005, "common near 95%%, Uncommon gone")
	r.session_min = 120.0
	var lucky := 0
	for i in 200000:
		if r.roll_tier() in ["rare", "epic", "legendary"]:
			lucky += 1
	check(absf(lucky / 200000.0 - 0.05 * 3.0) < 0.008, "rare+ about triples at full luck (got %.4f)" % (lucky / 200000.0))
	var capped_ok := true
	for i in 50000:
		if r.roll_tier("epic") == "legendary":
			capped_ok = false
	check(capped_ok, "a species capped at epic never rolls legendary")

	# --- Rare Hour: the window, its boost, the signal at each end.
	var h = fresh(path + ".h")
	var hour: int = h._local_minute() / 60
	h.rare_hour_start = hour
	check(h.in_rare_hour(), "inside Rare Hour when it started this hour")
	h.rare_hour_start = (hour + 2) % 24
	check(not h.in_rare_hour(), "outside Rare Hour two hours before it")
	h.rare_hour_start = (hour + 23) % 24
	h.rare_hour_min = 120
	check(h.in_rare_hour(), "a two-hour Rare Hour that began last hour is still on (wraps midnight too)")
	h.rare_hour_min = 60
	h.rare_hour_start = hour
	var boosted := 0
	for i in 200000:
		if h.roll_tier() in ["rare", "epic", "legendary"]:
			boosted += 1
	check(absf(boosted / 200000.0 - 0.05 * 2.0) < 0.006, "rare+ about doubles in Rare Hour (got %.4f)" % (boosted / 200000.0))
	h.rare_hour_enabled = false
	check(not h.in_rare_hour(), "Rare Hour off in settings means never")
	h.rare_hour_enabled = true
	var changes := []
	h.rare_hour_changed.connect(func(on): changes.append(on))
	h.rare_hour_start = (hour + 1) % 24
	work(h, 60 - h._local_minute() % 60 + 1)
	work(h, 61.0)
	check(changes == [true, false], "Rare Hour signals its start and end once each (got %s)" % [changes])
	check(h.rare_hour_ends() == "%02d:00" % ((hour + 2) % 24), "Rare Hour end time for the toast (got %s)" % h.rare_hour_ends())

	# --- The day's first visitor is Rare or better, once a day, within caps.
	var f = fresh(path + ".f")
	var first = f.roll_arrival()
	check(first[1] and first[0] in ["rare", "epic", "legendary"], "first visitor of the day is Rare+ (got %s)" % [first])
	check(not f.roll_arrival()[1], "the bonus is once a day")
	var bonus := {"rare": 0, "epic": 0, "legendary": 0}
	for i in 20000:
		f.first_bonus_day = ""
		bonus[f.roll_arrival("epic")[0]] += 1
	check(bonus["legendary"] == 0, "the bonus respects a species capped at Epic")
	check(absf(bonus["rare"] / 20000.0 - 0.78) < 0.02, "the bonus is about 78%% Rare (got %.3f)" % (bonus["rare"] / 20000.0))
	f.save()
	var f2 = fresh(path + ".f")
	f2.load_save()
	check(not f2.roll_arrival()[1], "a restart the same day does not pay the bonus again")
	clock += 86400.0
	check(f2.roll_arrival()[1], "the next day pays it again")
	clock -= 86400.0
	for x in [h, f, f2]:
		x.free()

	# --- Collection and sightings.
	check(e.record_sighting("kitten", "rare") == true, "first rare kitten is a first find")
	check(e.record_sighting("kitten", "rare") == false, "second is not")
	e.record_sighting("kitten", "common")
	check(e.sightings.size() == 2, "only rare and up go in the sightings diary (got %d)" % e.sightings.size())
	check(e.collection["kitten:rare"]["count"] == 2, "collection counts repeats")

	# --- Shop.
	var have: int = e.berries
	check(e.buy("hat_red", 50), "can buy an affordable item")
	check(e.berries == have - 50, "price taken")
	check(not e.buy("hat_red", 50), "cannot buy the same item twice")
	check(not e.buy("castle", 999999), "cannot buy what you cannot afford")

	# --- Dyes and treats (repeatable sinks).
	e.berries = 1000
	check(not e.buy_dye("bow", "sky"), "no dye for an item not owned")
	e.buy("bow", 50)
	var d0: int = e.berries
	check(e.buy_dye("bow", "sky") and e.berries == d0 - Wear.DYE_PRICE, "a dye costs DYE_PRICE for an owned item")
	check(not e.buy_dye("bow", "sky"), "a colour is bought once per item")
	e.set_dye("kitten", "bow", "sky")
	check(e.dyed["kitten"]["bow"] == "sky", "a bought colour can be worn")
	e.set_dye("kitten", "bow", "rose")
	check(e.dyed["kitten"]["bow"] == "sky", "an unbought colour cannot")
	var t0: int = e.berries
	check(e.buy_treat("rabbit") and e.buy_treat("rabbit") and e.berries == t0 - 2 * Wear.TREAT_PRICE, "treats are repeatable, TREAT_PRICE each")
	check(e.treats == ["rabbit", "rabbit"], "treats queue in order")
	var queue: Array = e.treats.duplicate()
	e.treats = ["panda", "rabbit", "panda"]
	check(e.next_treat(func(_s): return true) == "panda" and e.treats.size() == 3, "a treat is not used up by asking who is next")
	check(e.next_treat(func(s): return s != "panda") == "rabbit", "one that can't come now does not hold up the rest")
	check(e.next_treat(func(_s): return false) == "", "none can: nobody is called")
	e.treat_came("panda")
	check(e.treats == ["rabbit", "panda"], "one that came is used up, and only once")
	e.treats = queue

	# --- Visitors bringing presents, and the lucky charm.
	var g = fresh(path + ".g")
	var n := 400000
	var hits := {"common": 0, "legendary": 0}
	var by_tier := {}
	for t in hits:
		for i in n:
			var it: String = g.roll_brought_item(t, "kitten")
			if it != "":
				hits[t] += 1
				var pt: String = Wear.ITEMS[it][2]
				by_tier[pt] = by_tier.get(pt, 0) + 1
	check(absf(hits["common"] / float(n) - 0.0002) < 0.0001, "a Common visitor almost never brings a present (got %.5f)" % (hits["common"] / float(n)))
	check(absf(hits["legendary"] / float(n) - 0.03) < 0.003, "a Legendary one still rarely does (got %.4f)" % (hits["legendary"] / float(n)))
	check(by_tier.get("small", 0) > by_tier.get("large", 0) and by_tier.get("large", 0) > by_tier.get("perk", 0), "cheaper presents are likelier (%s)" % [by_tier])
	check(g.receive_brought("wizard_hat") and g.owns("wizard_hat") and not g.receive_brought("wizard_hat"), "a present not owned is free, once")
	g.rare_hour_enabled = false
	var charmed := 0
	var plain := 0
	for i in 200000:
		if g.roll_tier("legendary", 1.5) in ["rare", "epic", "legendary"]:
			charmed += 1
		if g.roll_tier() in ["rare", "epic", "legendary"]:
			plain += 1
	check(absf(float(charmed) / plain - 1.5) < 0.08, "the lucky charm's luck is half again (got %.2f)" % (float(charmed) / plain))
	g.free()

	# --- First finds pay; a full row pays once more.
	var ff = fresh(path + ".ff")
	ff.row_caps = {"panda": "epic"}
	var rows := []
	ff.row_completed.connect(func(sp, b): rows.append(sp))
	var b_before: int = ff.berries
	ff.record_sighting("panda", "rare")
	check(ff.berries == b_before + 40, "a first Rare find pays 40 berries")
	ff.record_sighting("panda", "rare")
	check(ff.berries == b_before + 40, "a repeat pays nothing")
	for t in ["common", "epic"]:
		ff.record_sighting("panda", t)
	check(rows == ["panda"] and ff.row_complete("panda"), "meeting every tier a species can roll completes its row, once")
	check(ff.berries == b_before + 40 + 5 + 100 + 500, "first finds and the row bonus add up (got %d)" % (ff.berries - b_before))
	# A Legendary visitor: a slot per secret colour, each a first find.
	ff.row_variants = {"unicorn": ["lavender", "sky"]}
	check(ff.record_sighting("unicorn", "legendary", "lavender"), "a Legendary visitor's first colour is a first find")
	check(ff.record_sighting("unicorn", "legendary", "sky"), "and so is a new colour of it")
	check(not ff.record_sighting("unicorn", "legendary", "sky"), "a colour met before is not")
	check(ff.row_complete("unicorn") and rows == ["panda", "unicorn"], "every colour met completes a visitor's row")
	check(ff.sightings[-1].get("variant") == "sky", "the diary keeps the colour")
	ff.free()

	# --- Saves from before four tiers fold in.
	var fo = fresh(path + ".fo")
	fo.row_caps = {"kitten": "epic", "unicorn": "legendary"}
	fo.row_variants = {"unicorn": ["lavender"]}
	fo.collection = {"kitten:uncommon": {"first": 5, "count": 3}, "kitten:common": {"first": 9, "count": 2},
		"kitten:legendary": {"first": 7, "count": 1}, "unicorn:legendary": {"first": 8, "count": 1}}
	fo.fold_old_tiers()
	check(not fo.collection.has("kitten:uncommon") and fo.collection["kitten:common"]["count"] == 5 and fo.collection["kitten:common"]["first"] == 5, "an Uncommon find becomes Common (got %s)" % [fo.collection])
	check(not fo.collection.has("kitten:legendary") and fo.collection.has("kitten:epic"), "an everyday Legendary becomes Epic")
	check(fo.collection.has("unicorn:legendary"), "a visitor's Legendary stays")
	# A critter from a later version, in a save an older one opens: 3.5 turned
	# the dragon's finds into one "dragon:epic", and saved it.
	var later := {"phoenix:legendary": {"first": 5, "count": 2}, "phoenix:legendary:ember": {"first": 5, "count": 1},
		"phoenix:legendary:ash": {"first": 6, "count": 1}, "kitten:common": {"first": 1, "count": 9}}
	fo.collection = later.duplicate(true)
	fo.fold_old_tiers()
	check(fo.collection == later, "a later version's critter keeps its finds (got %s)" % [fo.collection])
	fo.save()
	var again = fresh(path + ".fo")
	again.load_save()
	check(again.collection.size() == later.size() and again.collection.has_all(later.keys()), "and they are saved as they were")
	again.free()
	fo.free()

	# --- Bond.
	var bd = fresh(path + ".bond")
	var grew := []
	bd.bond_grew.connect(func(sp, lv): grew.append(lv))
	bd.berries = 5000
	bd.owned = ["bow", "beanie", "scarf"]
	bd.set_worn("rabbit", ["bow"])
	bd.set_worn("rabbit", ["bow"])
	check(int(bd.bond.get("rabbit", 0)) == 3, "dressing counts once per new item (got %s)" % bd.bond.get("rabbit", 0))
	for i in 4:
		bd.buy_treat("rabbit")
	check(bd.bond_level("rabbit") == 1 and grew == [1], "ten points is the first level, announced once")
	bd.add_bond("rabbit", 25)
	check(bd.bond_level("rabbit") == 2 and grew == [1, 2], "thirty is the second")
	bd.add_bond("rabbit", 100)
	check(bd.bond_level("rabbit") == 2 and grew.size() == 2, "nothing past the top level, nothing decays")
	bd.free()

	# --- Game design rules: rolls come from focus time; Spawn now costs berries;
	# Rare and better pick a species evenly.
	var gd = fresh(path + ".gd")
	check(gd.rolls_banked == 1.0, "a new save starts with one roll banked")
	check(gd.take_roll() and not gd.take_roll(), "an arrival takes a banked roll; with none left it gets no roll")
	work(gd, Economy.ROLL_EVERY_MIN * 2.0)
	check(is_equal_approx(gd.rolls_banked, 2.0), "focus time banks a roll every %.1f min (got %.2f)" % [Economy.ROLL_EVERY_MIN, gd.rolls_banked])
	work(gd, Economy.ROLL_EVERY_MIN * 20.0)
	check(gd.rolls_banked == Economy.ROLL_BANK_MAX, "the bank stops at %d" % int(Economy.ROLL_BANK_MAX))
	gd.berries = Economy.SPAWN_PRICE - 1
	check(not gd.pay_spawn() and gd.berries == Economy.SPAWN_PRICE - 1, "Spawn now needs %d berries" % Economy.SPAWN_PRICE)
	gd.berries = Economy.SPAWN_PRICE + 5
	check(gd.pay_spawn() and gd.berries == 5, "and takes them")
	var w := {"kitten": 1000.0, "rabbit": 0.001}
	var rabbits := {"common": 0, "rare": 0}
	for i in 2000:
		for t in rabbits:
			if gd.pick_species(t, w) == "rabbit":
				rabbits[t] += 1
	check(rabbits.common < 10, "a Common follows the visit weights (rabbits %d of 2000)" % rabbits.common)
	check(rabbits.rare > 850 and rabbits.rare < 1150, "a Rare ignores them, picking evenly (rabbits %d of 2000)" % rabbits.rare)
	gd.free()

	# --- A new player's first visitors: no kind twice until four have come.
	var even := {}
	for sp in Species.DATA:
		if not Species.is_special(sp):
			even[sp] = 1.0
	var twice := 0
	var fifth := {}
	for i in 60:
		var nf = fresh(path + ".nf")
		nf.rng.seed = i
		nf.record_sighting("unicorn", "legendary", "mint")   # a Legendary visitor is not one of the four
		var came := []
		for turn in Economy.NEW_FACES + 1:
			var tier: String = ["common", "common", "rare", "epic"][turn % 4]
			var sp: String = nf.pick_species(tier, nf.new_faces(even))
			if turn < Economy.NEW_FACES:
				twice += 1 if sp in came else 0
			else:
				fifth[sp in came] = true
			came.append(sp)
			nf.record_sighting(sp, tier)
		check(nf.new_faces(even) == even, "after four kinds it is luck again")
		nf.free()
	check(twice == 0, "the first %d kinds are all different, 60 players (%d came twice)" % [Economy.NEW_FACES, twice])
	check(fifth.has(true) and fifth.has(false), "and the fifth may be anybody")
	var few = fresh(path + ".few")
	few.record_sighting("kitten", "common")
	check(few.new_faces({"kitten": 1.0}) == {"kitten": 1.0}, "with only the kitten switched on, the kitten comes again")
	check(few.new_faces({"kitten": 1.0, "otter": 3.0}) == {"otter": 3.0}, "how often each visits is kept")
	few.seen_log_enabled = false
	check(few.new_faces(even) == even, "with the Seen Log off nobody knows who has been: luck")
	few.free()

	# --- v2.0's Seen Log into the Collection.
	var v = fresh(path + ".v2")
	v.import_v2_seen({"duck": {"common": 15, "rare": 1}, "kitten": {"legendary": 1}, "custom:x": {"rare": 5}})
	check(v.collection["duckling:common"]["count"] == 15 and v.collection.has("kitten:legendary"), "v2.0 sightings carry over, duck as duckling")
	check(not v.collection.has("custom:x:rare"), "custom critters are left for their own import")
	check(v.v2_custom_seen.get("custom:x", {}).get("rare", 0) == 5, "and their sightings are kept for when they come back")
	v.free()

	# --- Save and load round trip; a gap since the save counts as a long break.
	e.save()
	var saved_berries: int = e.berries
	var saved_session: float = e.session_min
	var e2 = fresh(path)
	e2.load_save()
	check(e2.berries == saved_berries, "berries survive a save and load")
	check(e2.collection.has("kitten:rare") and e2.owned.has("hat_red"), "collection and shop survive")
	check(e2.dyed.get("kitten", {}).get("bow", "") == "sky" and e2.treats.size() == 2, "dyes and treats survive")
	check(is_equal_approx(e2.session_min, saved_session), "an immediate reload keeps the session")
	clock += 3600.0
	var e3 = fresh(path)
	e3.load_save()
	check(is_equal_approx(e3.session_min, saved_session * 0.5), "reloading an hour later counts as a long break")
	# The PC's clock can be behind the save's at the start: years, with a dead
	# clock battery; hours, after Linux on the same PC. Windows sets it right.
	var right := clock
	clock = 1_420_070_400.0   # 2015
	var behind = fresh(path)
	behind.load_save()
	check(behind.session_min == 0.0 and behind.next_gift == 0, "a clock years behind the save's: a new session, so the day's gifts come")
	behind.free()
	clock = right - 3600.0 - 9 * 3600.0
	behind = fresh(path)
	behind.load_save()
	check(is_equal_approx(behind.session_min, saved_session), "nine hours behind: the session goes on")
	behind.free()
	clock = right

	# --- A night away resets the session; a new day resets the allowances;
	# berries are kept. Working across midnight keeps the session.
	var kept: int = e3.berries
	clock += 3 * 3600.0
	e3.went_away()
	clock += 8 * 3600.0
	e3.came_back(180.0)
	work(e3, 1.0)
	check(e3.session_min < 2.0 and e3.day_focus_min < 2.0, "a night away starts a new session and day")
	check(e3.berries >= kept + 10, "the new day's first session pays its bonus")
	var m = fresh(path + ".m")
	clock = 1_790_000_000.0 + 2000.0   # 23:46 local
	work(m, 60.0)
	check(m.session_min > 59.0, "working across midnight keeps the session (got %.1f)" % m.session_min)
	m.free()

	# --- The early gifts (D32): paid for focus, each once, in any order.
	clock = 1_790_000_000.0 + 9 * 3600.0
	var lad = fresh(path + ".early")
	var paid := []
	lad.early_gift.connect(func(i, b): paid.append([i, b]))
	check(lad.early_next() == [20.0, 0.0], "a new player's next gift: 20 minutes away (got %s)" % [lad.early_next()])
	work(lad, 19.0)
	check(paid.is_empty(), "nothing before 20 focus minutes")
	var b19: int = lad.berries
	work(lad, 1.5)
	check(paid == [[0, 1500]] and lad.berries >= b19 + 1500, "1,500 at 20 focus minutes (got %s)" % [paid])
	work(lad, 10.0)
	check(paid.size() == 1, "the first-hour gift waits for 60 minutes")
	# A second day, before the first hour is reached: its gift comes first.
	clock += 24 * 3600.0
	away(lad, 60.0 * 14)
	work(lad, 19.0)
	check(paid.size() == 1, "a second day counts at 20 minutes, not before")
	work(lad, 1.5)
	check(paid.size() == 2 and paid[1] == [2, 750], "750 on a second day of focus, before the first hour (got %s)" % [paid])
	work(lad, 10.0)
	check(paid.size() == 3 and paid[2] == [1, 500], "500 once the first hour is reached (got %s)" % [paid])
	work(lad, 120.0)
	check(paid.size() == 3, "more focus the same day pays no more")
	# Saved mid-ladder: nothing paid twice, the count carries on.
	lad.save()
	var lad2 = fresh(path + ".early")
	var paid2 := []
	lad2.early_gift.connect(func(i, b): paid2.append([i, b]))
	lad2.load_save()
	check(lad2.early_paid.size() == 3 and lad2.early_days == 2, "the ladder survives a save and load")
	# A third day, two days later (not in a row is fine).
	clock += 2 * 24 * 3600.0
	away(lad2, 60.0 * 14)
	check(not lad2.early_next().is_empty() and is_equal_approx(lad2.early_next()[0], 20.0), "the tray counts down to the third day's gift")
	work(lad2, 21.0)
	check(paid2 == [[3, 750]] and lad2.early_done(), "750 on a third day, and the ladder is done (got %s)" % [paid2])
	clock += 24 * 3600.0
	away(lad2, 60.0 * 14)
	work(lad2, 30.0)
	check(paid2.size() == 1 and lad2.early_next().is_empty(), "no more early gifts after the fourth")
	var total := 0
	for rung in Economy.EARLY_GIFTS:
		total += rung[2]
	check(total == 3500, "3,500 in all, as the Shop gift it replaces")
	lad.free()
	lad2.free()
	# A 3.1.0 save that had the Shop gift gets no ladder; one that did not, does.
	var had = fresh(path + ".had")
	had.from_dict({"version": Economy.SAVE_VERSION, "berries": 3600, "shop_gift_given": true})
	check(had.early_done(), "a save that had 3.1.0's Shop gift gets no early gifts")
	var fresh31 = fresh(path + ".new31")
	fresh31.from_dict({"version": Economy.SAVE_VERSION, "berries": 120})
	check(not fresh31.early_done() and fresh31.early_paid.is_empty(), "a 3.0 save starts the ladder")
	had.free()
	fresh31.free()
	var gift_b = fresh(path + ".gift")
	# --- Infinite berries (the developer's PC): spending never lowers them.
	gift_b.infinite = true
	gift_b._top_up()
	check(gift_b.berries == Economy.INFINITE, "infinite tops up")
	check(gift_b.pay_spawn() and gift_b.berries == Economy.INFINITE, "and a spend leaves it full")
	gift_b.infinite = false
	var gift_left: int = gift_b.berries
	check(gift_b.pay_spawn() and gift_b.berries == gift_left - Economy.SPAWN_PRICE, "off again, spending counts")
	gift_b.free()

	codes_checks(path)
	full_only_checks(path)
	book_checks(path)

	print("ECONOMY TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	for x in [e, e2, e3, r]:
		x.free()
	quit(0 if fails == 0 else 1)


func code_store(file: String) -> RefCounted:
	var c = Codes.new()
	c.path = file
	c.trust(Admin.TEST_KEYS)
	c.load_file()
	return c


func codes_checks(path: String) -> void:
	# Codes (codes.gd, docs/codes-plan.md): a pack's things are owned through
	# the codes store, never sold, never given.
	var cfile := path.get_base_dir().path_join("codes.json")
	var cs = code_store(cfile)
	var pe = fresh(path + ".codes")
	pe.codes = cs
	var pack: Dictionary = Codes.PACKS.supporter
	var things: Array = pack.clothes + pack.showpieces
	var shop_item := ""
	for id in Wear.ITEMS:
		if Wear.ITEMS[id][2] == "small" and Wear.only(id) == "":
			shop_item = id
			break
	pe.berries = 100000
	check(pe.buy(shop_item, Wear.price(shop_item)), "a Shop item is bought as before")
	for id in things:
		check(not pe.owns(id), "without the pack, %s isn't owned" % id)
		check(not pe.buy(id, 0) and not pe.buy(id, 8000), "and can't be bought, at no price or any")
	for dye in pack.dyes:
		check(not pe.owns_dye(shop_item, dye), "without the pack, the dye %s isn't owned" % dye)
		check(not pe.buy_dye(shop_item, dye), "and can't be bought")
	check(pe.berries == 100000 - Wear.price(shop_item) and pe.owned == [shop_item], "nothing else was spent or bought")
	cs.redeem(Admin.TEST_CODES.supporter)
	for id in things:
		check(pe.owns(id), "with the pack, %s is owned" % id)
		check(not id in pe.owned and not id in pe.gift_items, "through the codes, never copied into the save")
		check(not pe.buy(id, 0), "and still not bought")
	for dye in pack.dyes:
		check(pe.owns_dye(shop_item, dye), "the pack's dye %s colours any item" % dye)
	for id in Codes.PACKS.creator.clothes:
		check(not pe.owns(id), "the Supporter Pack holds no creator hat")
	for id in Wear.ITEMS:
		var is_pack: bool = Wear.ITEMS[id][2] == "pack"
		check(is_pack == (Codes.pack_of(id) != ""), "%s: tier pack exactly when a pack holds it" % id)
		if is_pack:
			check(Wear.price(id) == 0, "%s has no price" % id)
	# Wearing a pack item; the code gone, it comes off and the id stays.
	if pack.clothes.is_empty() or not Wear.has(pack.clothes[0]):
		print("PENDING: the pack's clothes are not in the catalogue yet (docs/codes-plan.md, step 5)")
	else:
		var hat: String = pack.clothes[0]
		pe.set_worn("kitten", [hat])
		check(pe.outfit("kitten") == [hat], "a pack item is worn")
		cs.forget()
		check(pe.outfit("kitten").is_empty() and pe.worn.kitten == [hat], "without the pack it comes off, and stays in the save")
		cs.redeem(Admin.TEST_CODES.supporter)
		check(pe.outfit("kitten") == [hat], "owning it again brings it back")
	pe.free()

	# 10,000 gifts and presents never give a pack item (with the pack not owned).
	cs.forget()
	var ge = fresh(path + ".packgifts")
	ge.codes = cs
	var given := 0
	var packed := 0
	for i in 10000:
		ge.gift_items = []
		ge.gifts_since_item = Economy.GIFT_PITY - 1   # an item every time
		ge._open_gift(0)
		for id in ge.gift_items:
			given += 1
			packed += int(Codes.pack_of(id) != "")
	check(given == 10000 and packed == 0, "10,000 gifts, no pack item (%d items, %d from a pack)" % [given, packed])
	var brought := 0
	packed = 0
	var kinds := ["kitten", "rabbit", "duckling", "hedgehog", "turtle", "squirrel", "otter", "panda", "unicorn", "golden_kitten"]
	for i in 10000:
		var id: String = ge.roll_brought_item("legendary", kinds[i % kinds.size()])
		if id != "":
			brought += 1
			packed += int(Codes.pack_of(id) != "")
	check(brought > 100 and packed == 0, "10,000 visitors, no pack item among their presents (%d presents)" % brought)
	ge.free()

	# The creator purse: paid once, survives a reload, paid again after Start over.
	cs.forget()
	var purse_path := path + ".purse"
	var ce = fresh(purse_path)
	ce.codes = cs
	cs.redeem(Admin.TEST_CODES.creator)
	check(ce.pay_purses(cs.purses()) == 25000 and ce.berries == 25000, "a creator code pays 25,000 berries")
	check(ce.pay_purses(cs.purses()) == 0 and ce.berries == 25000, "once")
	var ce2 = fresh(purse_path)
	ce2.load_save()
	ce2.codes = cs
	check(ce2.berries == 25000 and ce2.pay_purses(cs.purses()) == 0, "and not again after a reload")
	cs.redeem(Admin.TEST_CODES.creator_2)
	check(ce2.pay_purses(cs.purses()) == 25000 and ce2.berries == 50000, "a second creator code pays its own")
	ce2.start_over()
	check(ce2.berries == 0 and ce2.code_purses_paid.is_empty(), "Start over takes the berries back")
	var after = code_store(cfile)
	check(after.has_pack("creator") and after.held().size() == 2, "Start over leaves the codes alone")
	var ce3 = fresh(purse_path)
	ce3.load_save()
	ce3.codes = after
	check(ce3.pay_purses(after.purses()) == 50000 and ce3.berries == 50000, "the next launch pays them again, for a fresh start")
	check(ce3.pay_purses(after.purses()) == 0, "once")
	cs.forget()
	for x in [ce, ce2, ce3]:
		x.free()


func full_only_checks(path: String) -> void:
	# Step 5 (docs/split-build-plan.md): a full-only kind and a full-only item,
	# test-only entries until the dragon brings real ones (step 7).
	Species.custom["test-full-kind"] = {"full": true, "special": true}
	var kinds := Species.DATA.keys() + ["test-full-kind"]
	var met := 0
	for i in 1000:
		var pool: Array = Species.meetable(kinds, false)
		if pool.pick_random() == "test-full-kind":
			met += 1
	check(met == 0, "free never meets a full-only kind in 1000 picks (met %d)" % met)
	check(Species.meetable(kinds, true).has("test-full-kind"), "full can meet it")
	check(Species.meetable(["kitten", "unicorn"], false).size() == 2, "free still meets every kind it had")
	Species.custom.erase("test-full-kind")

	var item := "bow"
	Wear.EDITIONS[item] = "full"
	var ed := {"full": false}         # a lambda copies a local; a dictionary is shared
	var e = fresh(path + ".full_only")
	e.full_fn = func() -> bool: return ed.full
	e.berries = 10000
	check(not e.buy(item, Wear.price(item)) and not e.owns(item), "free can't buy a full-only item")
	ed.full = true
	check(e.buy(item, Wear.price(item)) and e.owns(item), "full can")
	ed.full = false
	check(e.owns(item), "and it is never taken away when the edition goes back to free")
	check(e.sold("glasses"), "free still buys an ordinary item")
	Species.custom["test-full-kind"] = {"full": true}
	check(not e.buy_treat("test-full-kind"), "free can't buy a full-only kind's treat")
	ed.full = true
	check(e.buy_treat("test-full-kind"), "full can")
	Species.custom.erase("test-full-kind")
	Wear.EDITIONS.erase(item)
	e.free()
	for f in [path + ".full_only", path + ".full_only.tmp", path + ".full_only.bak"]:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)


func book_checks(path: String) -> void:
	# The Behaviour Book's pages in the save (book.gd): additive, earning nothing.
	var bk = fresh(path + ".book")
	var berries0: int = bk.berries
	var before: Dictionary = bk.to_dict()
	check(bk.record_page("pair:sniff", ["kitten", "rabbit"], 0) == "first", "a page not seen before is a first")
	check(bk.record_page("pair:sniff", ["kitten", "rabbit"], 0) == "", "seen again with the same is nothing new")
	check(bk.record_page("pair:sniff", ["kitten:epic", "rabbit"], 2) == "better", "a rarer cast is a better stamp")
	check(bk.record_page("pair:sniff", ["kitten:rare", "rabbit"], 1) == "", "a lesser cast after a better one is nothing new")
	var e: Dictionary = bk.book["pair:sniff"]
	check(int(e.count) == 4 and int(e.best) == 2 and e.cast == ["kitten:epic", "rabbit"], "it counts every sighting and keeps the best: %s" % [e])
	check(int(e.first) == int(clock), "and when it was first seen")
	var after: Dictionary = bk.to_dict()
	for k in before:
		if k != "book" and k != "saved_at":
			check(str(after.get(k)) == str(before[k]), "pages earn nothing and change nothing else: %s" % k)
	check(bk.berries == berries0, "no berries for a page")
	check(bk.book_new() == ["pair:sniff"], "a new page is new")
	bk.book_looked()
	check(bk.book_new().is_empty(), "until the player has looked")
	# Every kind that has done a page is kept with it.
	check(e.by == ["kitten", "rabbit"], "both of a pair did it: %s" % [e.by])
	check(bk.record_page("pair:sniff", ["otter:common", "kitten:common"], 0) == "who" and e.by == ["kitten", "rabbit", "otter"], "another kind at a page seen already: %s" % [e.by])
	check(bk.record_page("pair:sniff", ["otter:common", "kitten:common"], 0) == "" and e.by.size() == 3, "the same again is nothing new")
	check(e.cast == ["kitten:epic", "rabbit"] and bk.book_new().is_empty(), "the stamp stays its earner's, and the page is not new")
	check(Book.did(bk.book, "pair:sniff", "otter") and not Book.did(bk.book, "pair:sniff", "panda") and Book.did(bk.book, "pair:sniff", "") and not Book.did(bk.book, "move:nap", ""), "who has done it can be asked")
	check(bk.berries == berries0, "no berries for who did it")
	bk.record_page("move:yawn", ["rabbit"], 0)
	check(bk.book_new() == ["move:yawn"], "then only what came since")
	check(bk.record_page("", ["rabbit"], 0) == "", "no page, nothing kept")
	# The save: an old one without the key loads as it was, an unknown page and unknown keys are kept.
	var d: Dictionary = bk.to_dict()
	check(d.has("book") and d.book.has("pair:sniff"), "the book is saved")
	d["book"]["pair:from_later"] = {"first": 5, "count": 1, "best": 9, "cast": ["griffin"], "new": false}
	d["book"]["junk"] = 4
	d["book"]["pair:from_later"]["new"] = "yes"
	d["from_a_later_version"] = {"x": 1}
	var back = fresh(path + ".book2")
	back.from_dict(d)
	check(back.book.has("pair:sniff") and int(back.book["pair:sniff"].best) == 2, "and loads")
	check(back.book.has("pair:from_later"), "a page this version has no table for is kept")
	check(not back.book.has("junk"), "a broken page is dropped")
	check(back.book_new() == ["move:yawn"], "a broken \"new\" is not new: %s" % [back.book_new()])
	check(back.to_dict().get("from_a_later_version", {}) == {"x": 1}, "unknown keys are not clobbered")
	# A 3.7 test copy's save, from before "by" was kept: it loads as it is, and
	# those of its best stamp are known to have done the page.
	var early = fresh(path + ".book6")
	var was := {"first": 7, "count": 9, "best": 2, "best_at": 8, "cast": ["kitten:epic", "rabbit:common"], "new": false}
	early.from_dict({"version": Economy.SAVE_VERSION, "berries": 250, "book": {"pair:sniff": was.duplicate(true)}})
	check(early.to_dict().book == {"pair:sniff": was}, "a book from before who did it was kept loads as it was: %s" % [early.book])
	check(Book.did(early.book, "pair:sniff", "rabbit") and not Book.did(early.book, "pair:sniff", "otter"), "with those of its stamp as who did it")
	check(early.record_page("pair:sniff", ["golden_kitten:legendary:ruby", "otter:common"], 3) == "better" and early.book["pair:sniff"].by == ["kitten", "rabbit", "golden_kitten", "otter"], "and they are not lost to a better stamp: %s" % [early.book["pair:sniff"]])
	# One from a later version, and a damaged one.
	early.from_dict({"version": Economy.SAVE_VERSION, "book": {"move:nap": {"first": 1, "count": 1, "best": 0, "cast": [], "by": ["griffin", "", "otter"], "later": 5}, "move:yawn": {"count": 1, "by": "x"}}})
	check(early.book["move:nap"].by == ["griffin", "otter"] and early.to_dict().book["move:nap"].later == 5, "a kind this version does not know is left as it is")
	check(early.book["move:yawn"].by == [], "a broken list is an empty one")
	early.free()
	# A 3.6 save: no book, and what 3.6 did not know itself is still there.
	var old = fresh(path + ".book3")
	old.from_dict({"version": Economy.SAVE_VERSION, "berries": 250})
	var plain = fresh(path + ".book5")
	plain.from_dict({"version": Economy.SAVE_VERSION, "berries": 250})
	check(old.book.is_empty() and old.berries == 250, "a save from before the book loads with an empty book")
	var od: Dictionary = old.to_dict()
	od.erase("book")
	var pd: Dictionary = plain.to_dict()
	pd.erase("book")
	check(str(od) == str(pd), "and otherwise exactly as before")
	plain.free()
	# The Seen Log off: nothing kept.
	var off = fresh(path + ".book4")
	off.seen_log_enabled = false
	check(off.record_page("pair:sniff", ["kitten", "rabbit"], 0) == "" and off.book.is_empty(), "with the Seen Log off the book is not kept")
	# Starting over clears it.
	back.start_over()
	check(back.book.is_empty(), "starting over clears the book")
	for x in [bk, back, old, off]:
		x.free()
