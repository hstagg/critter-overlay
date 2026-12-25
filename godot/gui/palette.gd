extends RefCounted
## The GUI's colours, dark and light: the look picked for 3.5.0, "Dusk with
## lights" (design/ui-3.5/look.md; design/ui-3.5/look_dark.py drew it and is
## the source, its `dusklit` and `light` tables). The dark theme is the one
## designed; the light theme follows it by the same rules.
##
## The rules, which the names below carry:
##   - The window is purple (`ground`, the sidebar `side`). A group of rows
##     is a soft panel (`surface`) and a thing you can pick up, a critter's
##     card or the status card, is one step lighter (`thing`).
##   - Nothing has an outline but what is selected or typed into. A quiet
##     button is a fill (`raised`). `line` is the panel's own colour, so the
##     many boxes drawn with a border of `line` keep their size and show no
##     edge.
##   - One purple: `btn` for the button and a switch that is on, `accent` for
##     bars, `acc_ink` for words and for the edge of what is selected, `well`
##     flat behind a small picture. A critter you have met stands in a light
##     of it (light.gd); each species had a pastel of its own until 3.5.0,
##     which the dark theme mixed to mud.
##   - Rarity keeps its own colours (TIERS).
## palette_test.gd holds every pair of words and ground to a contrast a
## person can read.

const DARK := {
	"ground": "#211838", "side": "#1A1230", "surface": "#2A2046", "thing": "#342859", "raised": "#4C3D84",
	"line": "#2A2046", "div": "#3E3266", "track": "#3F3369", "ink": "#F6F1FF", "ink2": "#CFC3E8", "ink3": "#AC9ECC",
	"ink_body": "#E3DAF3", "acc_ink": "#CDB4FF", "acc_ink_h": "#E2D2FF", "btn_ink": "#FFFFFF", "btn": "#7C4DD6", "btn_lip": "#4B2A8C",
	"accent": "#A98BF5", "sec_line": "#5A4A8C", "outline": "#CDB4FF", "lip": "#150E26",
	"nav_h": "#2F2452", "nav_sel": "#3B2D6A", "nav_sel_ink": "#F3EBFF", "seg_on": "#4C3D84",
	"chip_line": "#3F3369", "chip_sel": "#3A2C66", "knob": "#F5EFFC", "knob_off": "#AC9ECC", "toggle_off": "#3F3369",
	"tip_bg": "#F0E8FB", "tip_ink": "#251A35", "dng_bg": "#3A1A26", "dng_ink": "#FF9DB0", "dng_line": "#3A1A26",
	"dash": "#5B4C8A", "off_line": "#6E5F9A", "badge_line": "#1A1230", "ph_bg": "#241B3E", "ph_ink": "#9A8DBE", "sil": "#43366F",
	"ok_ring": "#1E3A2E", "zz": "#A9BBDD", "sp_kitten": "#6A50B4",
	"rh_bg": "#1D2442", "rh_line": "#1D2442", "rh_text": "#B8C5EE", "rh_ink": "#A9BBFF", "rh_moon": "#2A3360",
	"well": "#6A50B4", "tag_bg": "#211838",
}
const LIGHT := {
	"ground": "#EEE6FB", "side": "#E3D7F6", "surface": "#FAF7FF", "thing": "#FFFFFF", "raised": "#DDD0F5",
	"line": "#FAF7FF", "div": "#E9E0F5", "track": "#E0D5F3", "ink": "#261B3A", "ink2": "#564A6E", "ink3": "#6C6086",
	"ink_body": "#3D3152", "acc_ink": "#6B3FC0", "acc_ink_h": "#4F2B93", "btn_ink": "#FFFFFF", "btn": "#7C4DD6", "btn_lip": "#4B2A8C",
	"accent": "#8B62E0", "sec_line": "#CDBFE6", "outline": "#4A3466", "lip": "#CFC3E4",
	"nav_h": "#DDD0F4", "nav_sel": "#D5C6F2", "nav_sel_ink": "#2F1D5E", "seg_on": "#FFFFFF",
	"chip_line": "#E0D5F3", "chip_sel": "#EBE1FB", "knob": "#FFFFFF", "knob_off": "#FFFFFF", "toggle_off": "#C9BCE0",
	"tip_bg": "#2F2143", "tip_ink": "#F7F1FF", "dng_bg": "#FBDDE3", "dng_ink": "#A3283F", "dng_line": "#FBDDE3",
	"dash": "#C8BBDC", "off_line": "#B1A3C8", "badge_line": "#4A3466", "ph_bg": "#EFE9F8", "ph_ink": "#8F84A6", "sil": "#CDBFE8",
	"ok_ring": "#DDF3E8", "zz": "#5C6F86", "sp_kitten": "#D6C7F5",
	"rh_bg": "#E6ECFC", "rh_line": "#E6ECFC", "rh_text": "#3F4C78", "rh_ink": "#33479A", "rh_moon": "#D3DCF9",
	"well": "#D6C7F5", "tag_bg": "#FFFFFF",
}
# tier: fill, light tint, light ink, dark tint, dark ink ("fresh" is not a
# tier: the green for New and Yours, once Uncommon's)
const TIERS := {
	"common": ["#D9CEC2", "#F3EEE8", "#66594C", "#3A3330", "#DCCFC2"],
	"fresh": ["#86D9B0", "#E0F6EB", "#22795A", "#183A2E", "#8FE3BA"],
	"rare": ["#7FBCF5", "#E1EFFD", "#2363A8", "#182D47", "#9CCBFA"],
	"epic": ["#F590B4", "#FDE7EF", "#A62A5C", "#45192C", "#FFA6C6"],
	"legendary": ["#FFCF5C", "#FFF2CC", "#8C5A00", "#3D2E0C", "#FFD77A"],
	"mythic": ["#FF8A5C", "#FFE6DB", "#A83A12", "#4A1E12", "#FFB08F"],   # two Legendary visitors in one scene (book.gd)
}
const STATUS := {"running": "#4FB286", "paused": "#C9A13B", "napping": "#6C8DB0"}

# Words on what they sit on, and the contrast each pair must reach (WCAG):
# 7 for what is read first, 4.5 for the rest. palette_test.gd checks both
# tables against it.
const READS := [["ink", "ground", 7.0], ["ink", "surface", 7.0], ["ink", "thing", 7.0], ["ink", "raised", 7.0], ["ink", "seg_on", 7.0],
	["ink2", "ground", 4.5], ["ink2", "side", 4.5], ["ink2", "surface", 4.5], ["ink2", "thing", 4.5], ["ink2", "track", 4.5], ["ink2", "ph_bg", 4.5],
	["ink3", "surface", 4.5], ["ink3", "thing", 4.5], ["ink_body", "surface", 7.0],
	["acc_ink", "surface", 4.5], ["acc_ink", "thing", 4.5], ["acc_ink", "chip_sel", 4.5], ["acc_ink", "ground", 4.5],
	["nav_sel_ink", "nav_sel", 7.0], ["btn_ink", "btn", 4.5], ["dng_ink", "dng_bg", 4.5], ["tip_ink", "tip_bg", 7.0],
	["rh_text", "rh_bg", 4.5], ["rh_ink", "rh_bg", 4.5], ["ink", "tag_bg", 7.0]]


# "system", "light" or "dark", from Settings > App > Theme.
static var theme := "system"


static func is_dark() -> bool:
	match theme:
		"light":
			return false
		"dark":
			return true
	return DisplayServer.is_dark_mode()


static func colours(dark: bool) -> Dictionary:
	var src := DARK if dark else LIGHT
	var out := {}
	for k in src:
		out[k] = Color(src[k])
	return out


static func tier(name: String, dark: bool) -> Dictionary:
	var t: Array = TIERS[name]
	return {"fill": Color(t[0]), "tint": Color(t[3] if dark else t[1]), "ink": Color(t[4] if dark else t[2])}


static func contrast(a: Color, b: Color) -> float:
	# How far apart two colours are to read (WCAG): 1 the same, 21 black on white.
	var la := _luminance(a)
	var lb := _luminance(b)
	return (maxf(la, lb) + 0.05) / (minf(la, lb) + 0.05)


static func _luminance(c: Color) -> float:
	var out := 0.0
	var weights := [0.2126, 0.7152, 0.0722]
	var parts := [c.r, c.g, c.b]
	for i in 3:
		var v: float = parts[i]
		out += weights[i] * (v / 12.92 if v <= 0.03928 else pow((v + 0.055) / 1.055, 2.4))
	return out
