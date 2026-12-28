extends SceneTree
## Headless checks for svg_clean.gd (docs/custom-critters-build-plan.md, C2):
## the shipped templates split into their parts and pins; Inkscape,
## Affinity and Illustrator naming all match; hostile files are cleaned or
## refused; what comes out parses and draws.
## Run: godot --headless --path godot --script res://svg_clean_test.gd

const UserFolder := preload("res://user_folder.gd")   # not the player's folder
const Clean := preload("res://svg_clean.gd")
const KitData := preload("res://critters/kit/kit_data.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func draws(svg: String) -> bool:
	var img := Image.new()
	return img.load_svg_from_string(svg, 0.5) == OK and img.get_used_rect().size.x > 0


const HEAD := '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 300 280" width="300" height="280">'
const DOT := '<circle cx="150" cy="150" r="40" fill="#F6C28F" stroke="#6B4A3A" stroke-width="4"/>'


func _init() -> void:
	# --- The templates: each splits into its plan's parts and pins.
	for plan in ["side", "front", "upright", "blob"]:
		var text := FileAccess.get_file_as_string("res://templates/%s-1.svg" % plan)
		var r := Clean.split(text)
		var pl: Dictionary = KitData.PLANS[plan]
		check(r.error == "" and r.dropped.is_empty(), "%s template splits cleanly (%s %s)" % [plan, r.error, r.dropped])
		check(r.template == "%s-1" % plan, "%s template names its version" % plan)
		var missing: Array = pl.required.filter(func(p): return not r.parts.has(p))
		check(missing.is_empty(), "%s template has every required part (missing %s)" % [plan, missing])
		var strays: Array = r.parts.keys().filter(func(p): return not (p in pl.required or p in pl.optional))
		check(strays.is_empty() and r.unmatched.is_empty(), "%s template has no strays (%s %s)" % [plan, strays, r.unmatched])
		check(r.pins.has("eyes") and r.pins.size() >= pl.pins.size(), "%s template's pins come through (%d)" % [plan, r.pins.size()])
		var bad := 0
		for p in r.parts:
			if not draws(r.parts[p]):
				bad += 1
		check(bad == 0, "every %s part draws on its own (%d don't)" % [plan, bad])

	# --- Other apps' layer names.
	var affinity := HEAD + '<g id="Walk_Body" serif:id="walk body">%s</g><g id="Head1" serif:id="Head">%s</g><g serif:id="Eyes">%s</g></svg>' % [DOT, DOT, DOT]
	var ra := Clean.split(affinity)
	check(ra.parts.has("walk-body") and ra.parts.has("head") and ra.parts.has("eyes"), "Affinity's serif:id names match (%s)" % str(ra.parts.keys()))
	var illustrator := HEAD + '<g id="leg_x5F_front_1_">%s</g><g id="leg_x5F_back">%s</g><g id="Eyes_x5F_closed_2_">%s</g><g id="Front_x20_Leg_x20_Far">%s</g></svg>' % [DOT, DOT, DOT, DOT]
	var ri := Clean.split(illustrator)
	check(ri.parts.has("leg-front") and ri.parts.has("leg-back") and ri.parts.has("eyes-closed") and ri.parts.has("leg-front-far"),
		"Illustrator's escaped ids match (%s)" % str(ri.parts.keys()))
	var inkscape := HEAD.replace("<svg ", '<svg xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" ') \
		+ '<g inkscape:groupmode="layer" inkscape:label="Tail (optional)" id="layer3" transform="translate(10 0)">%s</g>' % DOT \
		+ '<g inkscape:groupmode="layer" inkscape:label="Ear" id="layer4" style="display:none">%s</g>' % DOT \
		+ '<g inkscape:groupmode="layer" inkscape:label="Doodles" id="layer5">%s</g></svg>' % DOT
	var rk := Clean.split(inkscape)
	check(rk.parts.has("tail") and rk.parts.has("ear-l"), "Inkscape labels match, \"(optional)\" and aliases too (%s)" % str(rk.parts.keys()))
	check(rk.parts.get("tail", "").contains("translate(10 0)"), "a layer's transform is kept")
	check(not rk.parts.get("ear-l", "").contains("display:none"), "a hidden layer comes out shown")
	check(rk.unmatched.is_empty() and rk.parts.has("doodles"), "an unknown layer is kept under its own name for the importer to ask about")
	check(Clean.normalise("Body_x5F_walk_3_") == "walk-body", "an alias after unescaping")
	var nolayers := Clean.split(HEAD + DOT + "</svg>")
	check(nolayers.error.begins_with("No layers found"), "a drawing with no layers says so")

	# --- Hostile files.
	var bomb := '<?xml version="1.0"?><!DOCTYPE svg [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;&a;&a;&a;&a;&a;&a;&a;">]>' + HEAD + '<g id="body"><text>&b;</text></g></svg>'
	check(Clean.clean(bomb).error != "", "an entity bomb is refused")
	var nasty := HEAD + '<script>alert(1)</script><g id="body" onload="alert(1)">' + DOT \
		+ '<use xlink:href="http://example.com/x.svg#a"/><use href="file:///C:/secret.svg#b"/>' \
		+ '<foreignObject><div xmlns="http://www.w3.org/1999/xhtml">hi</div></foreignObject>' \
		+ '<image href="data:image/png;base64,AAAA" width="10" height="10"/>' \
		+ '<rect width="10" height="10" fill="url(http://example.com/g)" style="fill:url(https://x/y);stroke:#000"/>' \
		+ '<style>@import url(http://example.com/a.css); .a{fill:#f00}</style>' \
		+ '<text>Hi</text></g></svg>'
	var c := Clean.clean(nasty)
	check(c.error == "", "a file with nasties is cleaned, not refused")
	for bad in ["<script", "onload", "example.com", "file:///", "foreignObject", "<image", "@import", "https://"]:
		check(not c.svg.contains(bad), "%s is gone" % bad)
	check(c.svg.contains("<circle") and c.svg.contains(".a{fill:#f00}"), "the drawing and its own styles stay")
	check(c.dropped.size() >= 4, "what went is said in plain words (%s)" % str(c.dropped))
	check(draws(c.svg), "the clean file draws")
	var clipped := HEAD + '<defs><clipPath id="in"></clipPath></defs><g clip-path="url(#in)">' + DOT + "</g></svg>"
	check(not draws(clipped) and not draws(Clean.clean(clipped).svg), "what is clipped to nothing stays hidden")
	check(Clean.clean(HEAD + "<style><![CDATA[.a{fill:#f00}]]></style>" + DOT + "</svg>").svg.contains(".a{fill:#f00}"), "styles in a CDATA block stay")
	var many := HEAD + '<path d="M0 0h1v1z"/>'.repeat(50000) + "</svg>"
	check(Clean.clean(many).error != "", "50,000 paths are refused")
	var doubled := func(levels: int) -> String:
		var d := HEAD + '<defs><g id="g0">' + DOT + "</g>"
		for i in levels:
			d += '<g id="g%d"><use href="#g%d"/><use href="#g%d"/></g>' % [i + 1, i, i]
		return d + '</defs><use href="#g%d"/></svg>' % levels
	check(Clean.clean(doubled.call(40)).error.contains("repeats"), "a drawing that doubles itself 40 times is refused")
	check(Clean.clean(HEAD + '<g id="a"><use href="#a"/></g></svg>').error.contains("repeats"), "and one that uses itself")
	check(Clean.clean(doubled.call(40).replace("<use href=", '<use href="#g0" xlink:href=')).svg.count("xlink:href") == 0, "a repeat is of one thing")
	check(Clean.clean(doubled.call(40).replace('xlink:href="', 'xlink:href="#g0" href="').replace("<use href=", '<use xlink:href="#g0" href=')).error.contains("repeats"), "whichever way it is written")
	check(Clean.clean(doubled.call(40).replace("<defs>", '<g id="g39"/><defs>')).error.contains("repeats"), "and the bigger of two with one name")
	for odd in ["&amp;", " ", "&apos;", "&#10;"]:
		check(Clean.clean(doubled.call(40).replace('"/>', odd + '"/>')).error.contains("repeats"), "or named with %s after it" % odd)
	for k in ["mask", "clip-path"]:
		var t: String = {"mask": "mask", "clip-path": "clipPath"}[k]
		for how in ['%s="url(#m)"', 'style="fill:red; %s : url(\'#m\')"']:
			var many_of := func(n: int) -> String:
				return HEAD + '<defs><%s id="m">' % t + DOT.repeat(n) + "</%s></defs>" % t + ("<g " + how % k + ">" + DOT + "</g>").repeat(n) + "</svg>"
			check(Clean.clean(many_of.call(200)).error.contains("repeats"), "200 shapes each with a %s of 200 are refused" % k)
			check(draws(Clean.clean(many_of.call(20)).svg), "20 with one of 20 are not")
	var line := '<path id="p" d="M0 0%s"/>' % "h1v1".repeat(20000)
	check(Clean.clean(HEAD + line + '<use href="#p"/>'.repeat(300) + "</svg>").error.contains("repeats"), "an outline of 40,000 points drawn 300 times is refused")
	check(draws(Clean.clean(HEAD + line + '<use href="#p"/></svg>').svg), "drawn twice it is not")
	check(Clean.clean(HEAD + '<g id="d">'.repeat(600) + DOT + "</g>".repeat(600) + "</svg>").error.contains("deep"), "600 groups in one another are refused")
	check(draws(Clean.clean(HEAD + "<g>".repeat(100) + DOT + "</g>".repeat(100) + "</svg>").svg), "100 are not")
	check(draws(Clean.clean(doubled.call(6)).svg), "64 repeats are not")
	check(draws(Clean.clean(HEAD + '<g id="head"><g id="head">' + DOT + "</g></g></svg>").svg), "nor two things with one name")
	# A blur: as strong as it says, times all that makes it bigger. A shape of the
	# strength refused here took from two seconds to eight, and ten took ten times that.
	var blurred := func(strength: String, inner: String, head := HEAD) -> String:
		return head + '<defs><filter id="b"><feGaussianBlur stdDeviation="%s"/></filter></defs>' % strength + inner + "</svg>"
	var soft := DOT.replace("/>", ' filter="url(#b)"/>')
	for inner in [soft, DOT.replace("/>", ' style="fill:red; filter : url( #b ) "/>'), '<g filter="url(#b)">' + DOT + "</g>",
			'<g transform="matrix(.97-.26.26.97 5 5)">' + soft + "</g>", '<g transform="translate(9000 0) rotate(90)">' + soft + "</g>",
			'<g transform="scale(100)"/>' + soft, '<g transform="scale(0.1)"><g transform="scale(10)">' + soft + "</g></g>"]:
		check(Clean.clean(blurred.call("4", inner)).error == "", "a blur of 4 is kept: %s" % inner)
		check(Clean.clean(blurred.call("1e6", inner)).error.contains("blur"), "one of a million is refused: %s" % inner)
	check(draws(Clean.clean(blurred.call("4", soft)).svg), "and the blurred shape draws")
	for inner in ['<g transform="scale(1000)">' + soft + "</g>", '<g style="transform:scale(1e3)">' + soft + "</g>", soft.replace("/>", ' transform="scale(50) scale(20)"/>'),
			'<g transform="matrix(1000 0 0 1000 0 0)">' + soft + "</g>", "<style>circle{transform:scale(1000)}</style>" + soft,
			"<defs>" + soft.replace("/>", ' id="s"/>') + '</defs><use href="#s" transform="scale(1000)"/>']:
		check(Clean.clean(blurred.call("4", inner)).error.contains("blur"), "nor may what is around it make a blur of 4 that strong: %s" % inner)
	check(Clean.clean(blurred.call("4", soft, HEAD.replace("0 0 300 280", "0 0 0.3 0.28"))).error.contains("blur"), "or the frame it is drawn in")
	check(Clean.clean(blurred.call("40", soft, HEAD.replace("0 0 300 280", "0 0 3000 2800"))).error == "", "a big drawing may have a big one")
	for two in ["0 1e6", "4,1e6", "4 1e6", "4 inf"]:
		check(Clean.clean(blurred.call(two, soft)).error.contains("blur"), "either of its two strengths counts: %s" % two)
	check(Clean.clean(blurred.call("lots", soft)).error.contains("blur"), "a strength that is no number is refused")
	for thin in ["150 0 0.3 280", "0 139 300 0.28"]:
		check(Clean.clean(blurred.call("4", soft, HEAD.replace("0 0 300 280", thin))).error.contains("blur"), "a long thin frame is measured by its shorter side: %s" % thin)
	var strong := '<feGaussianBlur stdDeviation="1e6"/>'
	for inside in ["<linearGradient>" + strong + "</linearGradient>", "<svg></svg><g>" + strong + "</g>", "<stop>" + strong + "</stop>", '<filter id="c">' + strong + "</filter>"]:
		var svg: String = Clean.clean(blurred.call('4"/>' + inside + '<feGaussianBlur stdDeviation="4', soft)).svg
		check(svg.count("feGaussianBlur") == 2 and not svg.contains("1e6"), "a blur further in than its filter goes: %s" % inside)
	check(not Clean.clean(HEAD + "<g>" + strong + "</g>" + DOT + "</svg>").svg.contains("1e6"), "and one outside any")
	for odd in ["0 0 -1e6 -1e6", "x 0 0 1e6 1e6", "0;0;1e6;1e6", "0 0 1e6;1e6", "0 0 1e6", "0 0 1e6 1e6 1"]:
		var r: Dictionary = Clean.clean(blurred.call("9e5", soft, HEAD.replace("0 0 300 280", odd)))
		check(r.error.contains("blur"), "a frame Godot can't read isn't the measure: %s" % odd)
	check(Clean.clean(HEAD.replace("0 0 300 280", " -5,\t.5  3e2 , 280.") + DOT + "</svg>").svg.contains("3e2"), "one it can read stays as it is written")
	check(Clean.clean(blurred.call("1e5", '<g transform="scale(0.001)"><svg></svg>' + soft + "</g>")).error.contains("blur"), "a group that makes it smaller is no excuse")
	check(Clean.clean(blurred.call("4", soft.repeat(300))).error == "", "300 blurred shapes are fine")
	check(Clean.clean(blurred.call("4", soft.repeat(500))).error.contains("repeats"), "500 are too many")
	for n in [3, 500]:
		var heap: String = '4"/><feGaussianBlur stdDeviation="'.repeat(n - 1) + "4"
		check(Clean.clean(blurred.call(heap, soft)).error.contains("repeats") == (n == 500), "and so are 500 on one shape, but not 3 (%d)" % n)
	# A drawing says how big it is, and is drawn no bigger than is any use.
	var at := "user://svg_clean_test.svg"
	var sizes := {}
	for w in ["300", "1200", "15000", "1e9", "inf", "200in", " 200inx", "100%", "900000%", "tabs"]:
		var f := FileAccess.open(at, FileAccess.WRITE)
		f.store_string((HEAD.replace('width="300" height="280"', 'width="%s" height="%s"' % [w, w]) if w != "tabs" else HEAD.replace("0 0 300 280", "0\t0\n15000\t14000").replace('width="300" height="280"', "")) + DOT + "</svg>")
		f.close()
		var img: Image = KitData._read(at)
		sizes[w] = img.get_size() if img != null else Vector2i.ZERO
	DirAccess.remove_absolute(at)
	var img_of := Image.new()
	check(sizes["300"].x == 225 and sizes["1200"].x == 900 and sizes["100%"].x == 225, "a drawing of 300 or 1,200 is drawn as it says (%s)" % sizes)
	for w in ["15000", "200in", " 200inx", "900000%", "tabs"]:
		check(sizes[w].x <= 1100 and sizes[w].x > 900, "one of %s is not (%s)" % [w, sizes[w]])
	check(sizes["1e9"] == Vector2i.ZERO and sizes["inf"] == Vector2i.ZERO, "one of a billion isn't drawn at all")   # Godot refuses to make it that much smaller
	for given in ["", 'width="100%" height="900%"', 'width="300"', 'height="280"', 'width="auto"', 'viewBox="x"']:
		var r := Clean.clean('<svg xmlns="http://www.w3.org/2000/svg" %s><rect width="3000" height="2000" fill="#f00"/></svg>' % given)
		img_of.load_svg_from_string(r.svg, 1.0)
		check(img_of.get_size() == Vector2i(300, 280), "a drawing with no frame gets the template's, not its shapes' size: '%s' (%s)" % [given, img_of.get_size()])
	var big := HEAD + "<!--" + "x".repeat(10 * 1024 * 1024) + "--></svg>"
	check(Clean.clean(big).error.contains("2 MB"), "10 MB is refused")
	check(Clean.clean("<html><body>hi</body></html>").error != "", "not an SVG is refused")
	check(Clean.clean("").error != "", "an empty file is refused")
	var round := Clean.clean(Clean.clean(nasty).svg)
	check(round.error == "" and round.svg == c.svg, "cleaning is stable: the clean output re-parses to itself")

	print("SVG CLEAN TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
