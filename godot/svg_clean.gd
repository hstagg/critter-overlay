extends RefCounted
## Makes a player's SVG safe to keep, and splits a layered drawing into kit
## parts (docs/custom-critters-build-plan.md, C2; problems P7, P8, P10).
##
## clean(text): parses with XMLParser and writes back only what is on the
## whitelist: drawing elements and presentation attributes, links only to
## things inside the file (url(#id), href="#id"). Scripts, foreign objects,
## pictures, text, entities and anything unknown are left out, and the
## result says what went, in plain words. Over MAX_BYTES or MAX_ELEMENTS is
## refused.
##
## split(text): the drawing's top-level groups are its layers. Each layer's
## name (Inkscape's label, Affinity's serif:id, or the id, with Illustrator's
## _x5F_ escapes and _1_ suffixes undone) is matched to a part name, through
## ALIASES for the common other names. Each part comes back as a whole SVG:
## the document's viewBox and <defs>, and only that layer (its transform
## kept, never hidden). A "pins" layer gives the pins (circles named
## pin-<name>); a "guide" layer is skipped.

const MAX_BYTES := 2 * 1024 * 1024
const MAX_ELEMENTS := 4000
const MAX_SHOWN := 10000             # with every <use> counted for all it repeats
const MAX_DEEP := 200                # groups in groups, and a <use> of a <use>
const BLURRED := 25                  # each blur on a shape counts for this many more: it takes that much longer

const UNITS := {"in": 96.0, "cm": 37.8, "mm": 3.78, "pt": 1.34, "pc": 16.0}   # px in one

const ELEMENTS := ["svg", "g", "path", "circle", "ellipse", "rect", "polygon", "polyline", "line",
	"defs", "clipPath", "mask", "linearGradient", "radialGradient", "stop", "use", "style",
	"filter", "feGaussianBlur"]
# Left out without a word: editor bookkeeping.
const QUIET := ["title", "desc", "metadata", "sodipodi:namedview", "inkscape:perspective",
	"inkscape:path-effect", "rdf:RDF"]
const SAID := {
	"text": "Text isn't drawn: convert text to paths before exporting.",
	"tspan": "Text isn't drawn: convert text to paths before exporting.",
	"image": "Pictures inside a drawing aren't used: draw the part instead.",
	"script": "A script was taken out.",
	"foreignObject": "Embedded web content was taken out.",
	"pattern": "Pattern fills aren't supported, so they were left out.",
	"symbol": "Symbols weren't used: expand them before exporting.",
	"marker": "Line markers (arrowheads) were left out.",
}
const ATTRS := ["id", "class", "d", "x", "y", "width", "height", "cx", "cy", "r", "rx", "ry",
	"x1", "y1", "x2", "y2", "points", "transform", "fill", "stroke", "stroke-width",
	"stroke-linejoin", "stroke-linecap", "stroke-miterlimit", "stroke-dasharray",
	"stroke-dashoffset", "stroke-opacity", "fill-opacity", "fill-rule", "clip-rule", "opacity",
	"clip-path", "mask", "filter", "offset", "stop-color", "stop-opacity", "gradientUnits",
	"gradientTransform", "spreadMethod", "fx", "fy", "fr", "viewBox", "preserveAspectRatio",
	"clipPathUnits", "maskUnits", "maskContentUnits", "href", "xlink:href", "stdDeviation",
	"display", "visibility", "style", "inkscape:label", "inkscape:groupmode", "serif:id",
	"color", "xmlns", "xmlns:xlink", "xmlns:inkscape", "xmlns:sodipodi", "xmlns:serif",
	"data-critter-template", "data-gait", "version"]
const ALIASES := {
	"body-walk": "walk-body", "walking-body": "walk-body", "walk": "walk-body",
	"sit-body": "body", "sitting-body": "body", "sit": "body", "sitting": "body",
	"loaf": "loaf-body", "nap": "loaf-body", "nap-body": "loaf-body", "sleep": "loaf-body",
	"stand": "stand-body", "standing": "stand-body",
	"eye": "eyes", "eyes-open": "eyes", "eyes-shut": "eyes-closed", "closed-eyes": "eyes-closed",
	"eye-closed": "eyes-closed", "blink": "eyes-closed",
	"mouth": "mouth-open", "open-mouth": "mouth-open", "beak-open": "mouth-open",
	"front-leg": "leg-front", "back-leg": "leg-back", "hind-leg": "leg-back", "leg-hind": "leg-back",
	"front-leg-far": "leg-front-far", "back-leg-far": "leg-back-far", "far-front-leg": "leg-front-far",
	"far-back-leg": "leg-back-far", "leg": "leg-near", "near-leg": "leg-near", "far-leg": "leg-far",
	"ear": "ear-l", "left-ear": "ear-l", "ear-left": "ear-l", "right-ear": "ear-r", "ear-right": "ear-r",
	"face": "head", "face-side": "head-side", "side-head": "head-side", "side-face": "head-side",
	"hat-layer": "head-front", "horns": "head-front", "mane": "back-extra", "shell": "back-extra",
	"bib": "front-extra", "wings": "wing", "wing-left": "wing-l", "wing-right": "wing-r",
	"left-wing": "wing-l", "right-wing": "wing-r", "pin": "pins", "joints": "pins",
}


# --- Text --------------------------------------------------------------------------

static func text_of(bytes: PackedByteArray) -> String:
	# The bytes as text, or "" if they aren't valid UTF-8. Checked here first:
	# the engine logs a line for every bad byte it meets, and a hostile file
	# can hold thousands (G3).
	var i := 0
	var n := bytes.size()
	while i < n:
		var b := bytes[i]
		var extra := 0
		if b < 0x80:
			i += 1
			continue
		elif b >= 0xC2 and b <= 0xDF:
			extra = 1
		elif b >= 0xE0 and b <= 0xEF:
			extra = 2
		elif b >= 0xF0 and b <= 0xF4:
			extra = 3
		else:
			return ""
		if i + extra >= n:
			return ""
		for k in extra:
			if bytes[i + 1 + k] & 0xC0 != 0x80:
				return ""
		i += 1 + extra
	return bytes.get_string_from_utf8()


# --- Cleaning -----------------------------------------------------------------------

static func clean(text: String) -> Dictionary:
	# {"svg": the clean text, "dropped": [plain words], "error": "" or why not}
	var r := parse(text)
	if r.error != "":
		return {"svg": "", "dropped": r.dropped, "error": r.error}
	return {"svg": write(r.root), "dropped": r.dropped, "error": ""}


static func parse(text: String) -> Dictionary:
	# The whitelisted tree: {"root": node, "dropped": [...], "error": ""}.
	# A node is {"tag", "attrs": {}, "kids": [], "text"}.
	var out := {"root": null, "dropped": [], "error": "", "shown": 0}
	if text.to_utf8_buffer().size() > MAX_BYTES:
		out.error = "That drawing is over 2 MB."
		return out
	if text.contains("<!ENTITY"):
		out.error = "That file defines entities, which aren't allowed."
		return out
	var xml := XMLParser.new()
	if xml.open_buffer(text.to_utf8_buffer()) != OK:
		out.error = "That file can't be read as SVG."
		return out
	var stack := []
	var quiet := 0                     # open guide layers: what is left out there isn't reported
	var skip := 0                      # depth inside a left-out element
	var count := 0
	var said := {}
	var ids := {}
	while xml.read() == OK:
		match xml.get_node_type():
			XMLParser.NODE_ELEMENT:
				var tag := xml.get_node_name()
				var empty := xml.is_empty()
				if skip > 0:
					if not empty:
						skip += 1
					continue
				# (A blur anywhere but straight in its filter, or anything else in one:
				# Godot and this file could take it for different things.)
				var astray: bool = not stack.is_empty() and (tag == "feGaussianBlur") != (stack[-1].tag == "filter")
				if not tag in ELEMENTS or astray or (tag == "use" and not _inside(xml)):
					if not tag in QUIET and quiet == 0:
						var why: String = SAID.get(tag, "A part the game can't draw (<%s>) was left out." % tag)
						if tag == "use":
							why = "A link to another file was taken out."
						if not said.has(why):
							said[why] = true
							out.dropped.append(why)
					if not empty:
						skip = 1
					continue
				count += 1
				if count > MAX_ELEMENTS:
					out.error = "That drawing has over %d shapes." % MAX_ELEMENTS
					return out
				var node := {"tag": tag, "attrs": _attrs(xml, out.dropped, said), "kids": [], "text": "", "pair": not empty}
				if not _is_frame(str(node.attrs.get("viewBox", ""))):
					node.attrs.erase("viewBox")   # as Godot does with one it can't read
				node["guide"] = tag == "g" and normalise(layer_name(node)) in ["guide", "guides"]
				if node.guide and not empty:
					quiet += 1
				if node.attrs.has("id"):
					ids.get_or_add(node.attrs.id, []).append(node)
				if stack.is_empty():
					if tag != "svg":
						out.error = "That file isn't an SVG drawing."
						return out
					out.root = node
					if not node.attrs.has("viewBox"):   # the template's: Godot would measure the shapes, however big
						for side in [["width", "300"], ["height", "280"]]:
							if _numbers(str(node.attrs.get(side[0], "%"))).is_empty() or "%" in str(node.attrs[side[0]]):
								node.attrs[side[0]] = side[1]
				else:
					stack[-1].kids.append(node)
				if not empty:
					stack.append(node)
			XMLParser.NODE_ELEMENT_END:
				if skip > 0:
					skip -= 1
					continue
				if not stack.is_empty():
					if stack[-1].get("guide", false):
						quiet -= 1
					stack.pop_back()
			XMLParser.NODE_TEXT, XMLParser.NODE_CDATA:
				if skip == 0 and not stack.is_empty() and stack[-1].tag == "style":
					# (Godot gives a CDATA block's text as its name.)
					stack[-1].text += _safe_css(xml.get_node_data() if xml.get_node_type() == XMLParser.NODE_TEXT else xml.get_node_name())
	if out.root == null and out.error == "":
		out.error = "That file isn't an SVG drawing."
	if out.root != null:
		out.shown = _shown(out.root, ids, {}, 0)
	if out.shown > MAX_SHOWN:
		out.error = "That drawing repeats its shapes too often, or its groups are too deep."
	elif out.root != null and text.contains("feGaussianBlur") and not _blur(out.root, ids, 1.0, _sheet_grows(out.root)) <= _sides(out.root)[0]:
		out.error = "That drawing has a blur bigger than the drawing itself."
	return out


static func _shown(n: Dictionary, ids: Dictionary, known: Dictionary, deep: int) -> int:
	# How many shapes are drawn, each <use> with all it brings in: a few lines
	# that each use the line before twice came to millions, and drawing them
	# took minutes and gigabytes. A mask or a clip path is drawn for each shape
	# that has it, and a long outline counts for more than one. Of two things
	# with one name, the bigger.
	if deep > MAX_DEEP:
		return MAX_SHOWN + 1
	var sum := 1 + (str(n.attrs.get("d", "")).length() + str(n.attrs.get("points", "")).length()) / 1000
	for name in _linked(n, ["filter"]):
		for f in ids.get(name, []):
			sum += BLURRED * maxi(1, f.kids.size())   # each blur in it is drawn
	for k in n.kids:
		sum += _shown(k, ids, known, deep + 1)
		if sum > MAX_SHOWN:
			return MAX_SHOWN + 1
	for to in _brings(n):
		if ids.has(to):
			if not known.has(to):
				known[to] = MAX_SHOWN + 1   # (while it is counted: one that uses itself)
				known[to] = ids[to].map(func(x): return _shown(x, ids, known, deep + 1)).max()
			sum += known[to]
	return mini(sum, MAX_SHOWN + 1)


static func _brings(n: Dictionary) -> Array:
	# The names of what is drawn along with it.
	var out := _linked(n, ["mask", "clip-path"])
	if n.tag == "use":
		out.append(str(n.attrs.get("href", n.attrs.get("xlink:href", ""))).trim_prefix("#"))
	return out


static func _linked(n: Dictionary, kinds: Array) -> Array:
	# The names its mask, clip path or filter gives, as an attribute or in its style.
	var out := []
	var says: Array = Array(str(n.attrs.get("style", "")).split(";"))
	for k in kinds:
		says.append(k + ":" + str(n.attrs.get(k, "")))
	for s in says:
		if s.contains("#") and s.strip_edges().to_lower().split(":")[0].strip_edges() in kinds:
			out.append(_name(s.get_slice("#", 1).get_slice(")", 0)))
	return out


static func _blur(n: Dictionary, ids: Dictionary, grown: float, sheet: bool) -> float:
	# The strongest blur drawn, in the drawing's own units. Drawing one takes
	# as long as it is strong: 8 seconds a shape for a million, and a group
	# that makes its shapes 1,000 times bigger makes their blur so too. (Only
	# called once _shown() has said there is an end to it.)
	grown *= _grows(str(n.attrs.get("transform", "")) + " " + str(n.attrs.get("style", "")))
	if is_nan(grown):
		grown = INF
	var most := 0.0
	for name in _linked(n, ["filter"]):
		for f in ids.get(name, []):
			for k in f.kids:
				var v := _numbers(str(k.attrs.get("stdDeviation", "0")))   # across, and down
				if v.is_empty() or (sheet and v.max() > 0.0):
					return INF
				most = maxf(most, v.max() * grown if v.max() > 0.0 else 0.0)
	for k in n.kids:
		most = maxf(most, _blur(k, ids, grown, sheet))
	for name in _brings(n):
		for x in ids.get(name, []):
			most = maxf(most, _blur(x, ids, grown, sheet))
	return most


static func _grows(transform: String) -> float:
	# How many times bigger it makes what is in it, at most. Smaller doesn't
	# count: Godot can lose its place in the groups and leave that one out.
	var by := 1.0
	for m in RegEx.create_from_string("(matrix|scale|skewX|skewY)\\s*\\(([^)]*)").search_all(transform):
		var v := _numbers(m.get_string(2))
		if not v.is_empty():
			by *= 1.0 + absf(tan(deg_to_rad(v[0]))) if m.get_string(1).begins_with("skew") else v.slice(0, 4).max()
	return maxf(by, 1.0)


static func _numbers(text: String) -> Array:
	# Every number in it, without its sign: they needn't have spaces between
	# them. Godot takes "inf" and "nan" for numbers too.
	return RegEx.create_from_string("(?i)inf|nan|(\\d+\\.?\\d*|\\.\\d+)(e[-+]?\\d+)?").search_all(text).map(
		func(x): return INF if x.get_string()[0].to_lower() in ["i", "n"] else x.get_string().to_float())


static func _sheet_grows(root: Dictionary) -> bool:
	# A style sheet that makes things bigger: which ones isn't worked out.
	return root.text.contains("matrix") or root.text.contains("scale") or root.text.contains("skew") if root.tag == "style" \
		else root.kids.any(_sheet_grows)


static func pixels(root: Dictionary) -> float:
	# The longer side it says it has, in pixels.
	var whole: float = _sides(root)[1]
	return maxf(maxf(_length(root, "width", whole), _length(root, "height", whole)), 1.0)


static func _length(root: Dictionary, side: String, whole: float) -> float:
	var said := str(root.attrs.get(side, "100%")).to_lower()
	var by := whole / 100.0 if said.contains("%") else 1.0
	for u in UNITS:
		if said.contains(u):   # anywhere in it, as Godot looks
			by = maxf(by, UNITS[u])
	var v := _numbers(said)
	return v[0] * by if not v.is_empty() else whole


static func _is_frame(box: String) -> bool:
	var n := "[-+]?(\\d+\\.?\\d*|\\.\\d+)([eE][-+]?\\d+)?"
	return RegEx.create_from_string("^\\s*%s[\\s,]+%s[\\s,]+%s[\\s,]+%s\\s*$" % [n, n, n.trim_prefix("[-+]?"), n.trim_prefix("[-+]?")]).search(box) != null


static func _sides(root: Dictionary) -> Array:
	# The drawing's shorter and longer side, in its own units.
	var v := _numbers(str(root.attrs.get("viewBox", ""))).slice(2)
	if v.is_empty():
		v = [_length(root, "width", 300.0), _length(root, "height", 280.0)]
	return [v.min(), v.max()] if v.max() < INF else [0.0, INF]


static func _name(v: String) -> String:
	# A name as Godot reads it: without these, anywhere in it.
	for c in ["&", "\"", "'", "<", ">"]:
		v = v.replace(c, "")
	return v.strip_edges()


static func _inside(xml: XMLParser) -> bool:
	# A <use> may only point at something in the same file.
	for i in xml.get_attribute_count():
		if xml.get_attribute_name(i) in ["href", "xlink:href"]:
			return xml.get_attribute_value(i).begins_with("#")
	return false


static func _attrs(xml: XMLParser, dropped: Array, said: Dictionary) -> Dictionary:
	var a := {}
	for i in xml.get_attribute_count():
		var k := xml.get_attribute_name(i)
		var v := xml.get_attribute_value(i)
		if not k in ATTRS and not k.begins_with("data-"):
			continue
		if k in ["href", "xlink:href"]:
			if not v.begins_with("#") or (k == "xlink:href" and a.has("href")):
				continue
			a.erase("xlink:href")   # one of the two: Godot draws both
		if k in ["id", "href", "xlink:href"]:
			v = _name(v)
		if k == "style":
			v = _safe_css(v)
		elif v.contains("url(") and not _urls_inside(v):
			if not said.has("url"):
				said["url"] = true
				dropped.append("A link to another file was taken out.")
			continue
		if k == "filter" and v != "" and not v.begins_with("url(#"):
			continue
		a[k] = v
	return a


static func _urls_inside(v: String) -> bool:
	var i := v.find("url(")
	while i >= 0:
		var rest := v.substr(i + 4).strip_edges().trim_prefix("'").trim_prefix("\"")
		if not rest.begins_with("#"):
			return false
		i = v.find("url(", i + 4)
	return true


static func _safe_css(css: String) -> String:
	# No imports, no expressions, no links outside the file.
	var out := ""
	for decl in css.split(";"):
		var d := decl.strip_edges()
		if d == "":
			continue
		var low := d.to_lower()
		if low.contains("@import") or low.contains("expression(") or low.contains("javascript:"):
			continue
		if low.contains("url(") and not _urls_inside(d):
			continue
		out += d + ";"
	return out


static func write(n: Dictionary) -> String:
	var s: String = "<" + n.tag
	for k in n.attrs:
		s += ' %s="%s"' % [k, str(n.attrs[k]).xml_escape(true)]
	if n.kids.is_empty() and n.text == "" and not n.get("pair", false):
		return s + "/>"   # as it was written: Godot clips to an empty <clipPath></clipPath>, and not to a <clipPath/>
	s += ">" + str(n.text).xml_escape()
	for k in n.kids:
		s += write(k)
	return s + "</%s>" % n.tag


# --- Splitting into parts ---------------------------------------------------------

static func normalise(name: String) -> String:
	# One spelling for a layer name from any app (P7).
	var s := name
	var re := RegEx.create_from_string("_x([0-9A-Fa-f]{2})_")
	for m in re.search_all(s):
		s = s.replace(m.get_string(), char(m.get_string(1).hex_to_int()))
	s = s.to_lower().replace("(optional)", "").strip_edges()
	s = RegEx.create_from_string("(_\\d+_|_\\d+)$").sub(s, "")
	s = s.replace("_", "-").replace(" ", "-")
	while s.contains("--"):
		s = s.replace("--", "-")
	s = s.trim_prefix("-").trim_suffix("-")
	return ALIASES.get(s, s)


static func layer_name(n: Dictionary) -> String:
	for k in ["inkscape:label", "serif:id", "id"]:
		if n.attrs.has(k) and str(n.attrs[k]) != "":
			return str(n.attrs[k])
	return ""


static func split(text: String) -> Dictionary:
	# {"parts": {part: svg}, "pins": {name: [x, y]}, "unmatched": [names],
	#  "template": "side-1" or "", "gait": "", "dropped": [...], "error": ""}
	var out := {"parts": {}, "pins": {}, "unmatched": [], "template": "", "gait": "", "dropped": [], "error": ""}
	var r := parse(text)
	out.dropped = r.dropped
	if r.error != "":
		out.error = r.error
		return out
	var root: Dictionary = r.root
	out.template = str(root.attrs.get("data-critter-template", ""))
	out.gait = str(root.attrs.get("data-gait", ""))
	var defs := ""
	var head := {}
	for k in root.attrs:
		if not k.begins_with("data-") and not k.begins_with("inkscape:") and k != "serif:id":
			head[k] = root.attrs[k]
	if not head.has("xmlns"):
		head["xmlns"] = "http://www.w3.org/2000/svg"
	var layers := []
	for kid in root.kids:
		match kid.tag:
			"defs", "style":
				defs += write(kid)
			"g":
				layers.append(kid)
	for g in layers:
		var raw := layer_name(g)
		var part := normalise(raw)
		if part in ["guide", "guides", "background", "reference"]:
			continue
		if part == "pins":
			out.pins = _pins(g)
			continue
		if g.kids.is_empty():
			continue   # an empty layer: that part isn't drawn
		if part == "" or out.parts.has(part):
			out.unmatched.append(raw if raw != "" else "(a layer with no name)")
			continue
		var layer: Dictionary = g.duplicate(true)
		layer.attrs.erase("style")       # hidden in the template, shown as a part
		layer.attrs.erase("display")
		layer.attrs.erase("visibility")
		var doc := {"tag": "svg", "attrs": head, "kids": [], "text": ""}
		out.parts[part] = write(doc).trim_suffix("/>") + ">" + defs + write(layer) + "</svg>"
	if layers.is_empty():
		out.error = "No layers found. Start from a template, or name a group for each part."
	return out


static func _pins(g: Dictionary) -> Dictionary:
	# Circles named pin-<name> (or <name>), moved by a plain translate on the
	# layer if there is one.
	var off := _translate(str(g.attrs.get("transform", "")))
	var out := {}
	for c in g.kids:
		if c.tag != "circle":
			continue
		var name := layer_name(c).to_lower().trim_prefix("pin-").trim_prefix("pin_")
		if name == "":
			continue
		var at := Vector2(float(c.attrs.get("cx", "0")), float(c.attrs.get("cy", "0"))) + off \
			+ _translate(str(c.attrs.get("transform", "")))
		out[name] = [at.x, at.y]
	return out


static func _translate(t: String) -> Vector2:
	var m := RegEx.create_from_string("translate\\(\\s*([-0-9.eE]+)[\\s,]+([-0-9.eE]+)?").search(t)
	if m == null:
		return Vector2.ZERO
	return Vector2(float(m.get_string(1)), float(m.get_string(2)) if m.get_string(2) != "" else 0.0)
