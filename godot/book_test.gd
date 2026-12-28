extends SceneTree
## Headless checks for book.gd, the Behaviour Book's pages: every move and
## scene in the game's tables has a page, every page has its words, the tier
## rule gives what design/behaviour-book/README.md says it does, and a page
## that needs a full-only kind is locked in the free edition.
## Run: godot --headless --path godot --script res://book_test.gd

const Book := preload("res://book.gd")
const Pairs := preload("res://pairs.gd")
const Behaviours := preload("res://behaviours.gd")
const Species := preload("res://species.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _init() -> void:
	var pages: Array = Book.pages()
	check(pages.size() >= 40, "the book has %d pages" % pages.size())

	# Every scene in the table has its page, and the bump.
	for n in Pairs.PAIRS:
		check(Book.has("pair:" + str(n)), "the scene %s has a page" % n)
	check(Book.has("pair:bump"), "the bump has a page")
	# Every move someone does has its page.
	for b in Behaviours.REGISTRY:
		var anyone := false
		for sp in Species.DATA:
			if b in Species.row(sp)["idles"]:
				anyone = true
		if anyone:
			check(Book.page_for_move(str(b)) != "", "the move %s has a page" % b)
	for sp in Species.DATA:
		for b in Species.row(sp)["idles"]:
			check(Book.page_for_move(str(b)) != "", "%s's %s has a page" % [sp, b])

	# Every page: its words written, in the book's own plain style.
	var ids := {}
	var chapters := Book.CHAPTERS.map(func(c): return c[0])
	for p in pages:
		check(not ids.has(p.id), "%s is in the book once" % p.id)
		ids[p.id] = true
		check(Book.WORDS.has(p.id), "%s has its words written in WORDS" % p.id)
		for k in ["name", "line", "hint"]:
			var s: String = p[k]
			check(s.strip_edges() != "", "%s has a %s" % [p.id, k])
			check(not "—" in s and not "–" in s, "%s's %s has no long dash" % [p.id, k])
			check(not "\"" in s, "%s's %s has no straight quotes" % [p.id, k])
		check(p.name.length() <= 24, "%s's name fits a line: %s" % [p.id, p.name])
		check(p.line.length() <= 110, "%s's line is one or two lines: %d letters" % [p.id, p.line.length()])
		check(p.hint.length() <= 80, "%s's hint is short: %d letters" % [p.id, p.hint.length()])
		check(p.line.ends_with(".") and p.hint.ends_with("."), "%s's line and hint end in a full stop" % p.id)
		check(p.chapter in chapters, "%s is in a chapter: %s" % [p.id, p.chapter])
		check(p.tier in Book.TIERS, "%s has a tier: %s" % [p.id, p.tier])
		check(not p.who.is_empty() and p.who.all(func(s): return not s.is_empty()), "%s has someone to play it" % p.id)
		var cast: Array = Book.default_cast(p)
		check(cast.size() == (1 if p.kind == "move" else 2), "%s plays with %d" % [p.id, cast.size()])
		check(Book.cast_points(cast) == p.points, "%s's own cast scores its tier" % p.id)
	# Words for a page the tables no longer make are words nobody reads.
	for id in Book.WORDS:
		var later := str(id).contains("dragon") or str(id) in ["move:fire", "move:smokerings", "moment:tail_nip"]
		if not later:
			check(ids.has(id), "the words for %s belong to a page" % id)

	# The tier rule.
	check(Book.tier_of(0) == "common", "0 points is Common")
	check(Book.tier_of(1) == "rare", "1 point is Rare")
	check(Book.tier_of(2) == "epic", "2 points is Epic")
	for n in [3, 4, 5]:
		check(Book.tier_of(n) == "legendary", "%d points is Legendary" % n)
	check(Book.tier_of(6) == "mythic", "6 points is Mythic")
	check(Book.cast_points(["kitten:common", "rabbit:common"]) == 0, "two Commons score 0")
	check(Book.cast_points(["kitten:rare", "rabbit:epic"]) == 3, "a Rare and an Epic score 3")
	check(Book.cast_points(["unicorn:legendary"]) == 3, "a unicorn scores 3")
	check(Book.cast_points(["dragon:legendary:jade", "dragon:legendary:imperial"]) == 6, "two dragons score 6")
	check(Book.page("move:stretch").tier == "common", "the stretch is Common")
	check(Book.page("pair:sniff").tier == "common", "the sniff is Common")
	check(Book.page("pair:sniff").chapter == "meetings", "the sniff is a Meeting")
	check(Book.page("pair:kitten_tussle").chapter == "friends", "the kitten tussle is in Friends and rivals")
	check(Book.page("move:prance").tier == "legendary", "the prance needs a unicorn: Legendary")
	check(Book.page("move:prance").chapter == "legends", "the prance is in Legends")
	check(Book.page("move:dance").chapter == "yours", "the dance is because of you")
	check(Book.page("move:hunt").chapter == "tricks", "the hunt is a Party trick")
	check(Book.page("move:stretch").chapter == "habits", "the stretch is an Everyday habit")

	# Moves under other names join their page; a homemade clip has none.
	check(Book.page_for_move("clip:stretch") == "move:stretch", "a clip named stretch ticks the stretch")
	check(Book.page_for_move("clip:not_a_move") == "", "an unknown clip ticks nothing")

	# Casts.
	check(Book.cast_key("kitten", "rare") == "kitten:rare", "a cast key")
	check(Book.cast_key("golden_kitten", "legendary", "rose") == "golden_kitten:legendary:rose", "a cast key with a colour")
	var u: Array = Book.unpack("kitten:rare")
	check(u[0] == "kitten" and u[1] == Species.version_for("kitten", "rare") and u[2] == "", "a cast key unpacked")
	var sniff: Array = Book.default_cast(Book.page("pair:sniff"))
	check(sniff[0].split(":")[0] != sniff[1].split(":")[0], "an any-two scene plays with two kinds: %s" % [sniff])
	var shadows := {}
	for id in ["move:stretch", "move:yawn", "move:nap", "move:sneeze", "move:listen", "pair:sniff", "pair:play_bow", "pair:bump"]:
		shadows[Book.default_cast(Book.page(id))[0]] = true
	check(shadows.size() >= 3, "pages any kind can do are shown by different kinds: %s" % [shadows.keys()])
	check(Book.default_cast(Book.page("move:stretch")).all(func(k): return not Species.is_special(k.split(":")[0])), "an everyday page's shadow is an everyday kind")
	# The best a page can be stamped: everyday kinds top out at Epic.
	check(Book.best_points(Book.page("move:stretch")) == 3, "the stretch's best is a visitor's: Legendary")
	check(Book.tier_of(Book.best_points(Book.page("move:nose_twitch"))) == "epic", "the nose twitch's best is a Lop rabbit's: Epic")
	check(Book.tier_of(Book.best_points(Book.page("pair:sniff"))) == "mythic", "two visitors sniffing would be Mythic")
	check(Book.tier_of(Book.best_points(Book.page("pair:near_miss"))) == "legendary", "an Epic kitten and an Epic rabbit: Legendary")

	# What the free edition is asked to fill it can, up to each page's best stamp.
	for p in Book.pages().filter(func(q): return not Book.locked(q, false)):
		var free: Dictionary = p.merged({"who": p.who.map(func(side): return Species.meetable(side, false))}, true)
		check(free.who.all(func(side): return not side.is_empty()) and Book.best_points(free) == Book.best_points(p), "%s: free can have all its stamps" % p.id)

	# Locks: a page that needs a full-only kind, in the free edition.
	Species.marked["unicorn"] = true
	Book.rebuild()
	check(Book.locked(Book.page("move:prance"), false), "free sees the unicorn's prance locked")
	check(not Book.locked(Book.page("move:prance"), true), "full sees it open")
	check(not Book.locked(Book.page("pair:sniff"), false), "free sees the sniff open")
	Species.marked.erase("unicorn")
	Book.rebuild()
	check(not Book.locked(Book.page("move:prance"), false), "with no kind marked, nothing is locked")

	# The stamps a page can carry, and what would better it.
	var miss := Book.page("pair:near_miss")
	check(Book.rungs(miss) == ["common", "rare", "epic", "legendary"], "two everyday kinds: Common to Legendary (%s)" % [Book.rungs(miss)])
	check(Book.rungs(Book.page("move:nose_twitch")) == ["common", "rare", "epic"], "one everyday kind stops at Epic")
	check("mythic" in Book.rungs(Book.page("pair:sniff")), "any two can be two visitors: Mythic")
	check(Book.next_stamp(miss, 0) == "For a Rare stamp, see it with a Rare critter.", Book.next_stamp(miss, 0))
	check(Book.next_stamp(miss, 1) == "For an Epic stamp, see it with an Epic critter or two Rare ones.", Book.next_stamp(miss, 1))
	check(Book.next_stamp(miss, 4) == "", "nothing better than its best")
	for p in Book.pages():
		check(not Book.rungs(p).is_empty() and Book.rungs(p)[0] == p.tier, "%s: its stamps start at its own tier" % p.id)
		check(Book.next_stamp(p, Book.best_points(p)) == "", "%s: nothing past its best" % p.id)

	# Finding pages: every filter alone and together, in the book's order.
	var got := {"pair:near_miss": {"best": 1, "cast": ["kitten:rare", "rabbit:common"], "new": true}, "move:nap": {"best": 0, "new": false}}
	check(Book.find(got).size() == Book.pages().size(), "no filter: the whole book")
	check(Book.find(got, {"seen": "seen"}).size() == 2 and Book.find(got, {"seen": "not"}).size() == Book.pages().size() - 2, "seen, and not")
	check(Book.find(got, {"seen": "new"}).map(func(p): return p.id) == ["pair:near_miss"], "new")
	check(Book.find(got, {"stamp": "rare"}).map(func(p): return p.id) == ["pair:near_miss"], "by stamp")
	check(Book.find(got, {"critter": "rabbit", "chapter": "friends", "seen": "seen"}).size() == 1, "together")
	check(Book.find(got, {"critter": "kitten", "seen": "seen"}).size() == 1 and "move:nap" in Book.find(got, {"critter": "kitten", "seen": "not"}).map(func(p): return p.id), "seen, of one critter's, is what it did itself")
	check(Book.find(got, {"words": " KITTEN tussle"}).size() == 1, "by words, any case")

	print("book_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
