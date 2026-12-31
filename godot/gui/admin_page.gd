extends RefCounted
## Settings > Admin: the developer's page for auditing a build. Spawn any
## critter in any tier, look or colour; play every move of a species in
## turn; force a pair; try clothes on; set off events. Below, the audit: each
## check has a Run button where the app can set it up, Pass / Fix / Idea, and
## a note. Notes are saved as they are typed to audit.json and audit.md in
## the app's data folder (%APPDATA%\Critter Overlay), where Claude reads them,
## and "Copy for Claude" puts the same text on the clipboard.
##
## Only in the admin build (build-v3.ps1 -Admin); the player build leaves this
## file and admin.gd out. Running from source: --admin.

const Palette := preload("res://gui/palette.gd")
const UI := preload("res://gui/ui.gd")
const K := preload("res://gui/controls.gd")
const Species := preload("res://species.gd")
const Wear := preload("res://wear.gd")
const Pairs := preload("res://pairs.gd")
const Collection := preload("res://gui/collection.gd")
const Admin := preload("res://admin.gd")
const Book := preload("res://book.gd")
const Updater := preload("res://updater.gd")
const Pages := preload("res://gui/settings_pages.gd")

const SAVE := "user://audit.json"
const NOTES := "user://audit.md"
const TIERS := ["common", "rare", "epic", "legendary"]
const VERDICTS := [["pass", "Pass"], ["fix", "Fix"], ["idea", "Idea"]]
const CANVAS := "https://claude.ai/artifact/7A758ZZf5x3q7rvMhvAne4"

var w: Window                      # settings_window.gd
var sp := "kitten"
var tier := "common"
var look := 0                      # 0 the tier's own look, 1 the Common look, then each version or colour
var count := 1
var pose := "walk"
var move := 0
var pair_i := 0
var item_i := 0
var drawn_move := 0
var drawn_scene := 0
var book_i := 0
var audit := {"round": 1, "items": {}, "ideas": ""}
var _loaded := false
var _public: MarginContainer       # holds the card that says which version is public


func _init(win: Window) -> void:
	w = win


func A():
	return w.main.admin


# --- The checks ---------------------------------------------------------------------

func checks() -> Array:
	# [group, id, title, how, action]. An action is what Run does (see _run).
	var out := []
	for s in Species.DATA:
		var name := Collection.species_name(s)
		out.append(["The cast", "moves:" + s, "%s: every move" % name,
			"Walk, sit, each of its moves, a nap and waking, one after another. Blinks, legs, the face in each pose, the sound when popped.", "moves:" + s])
		if Species.is_special(s):
			out.append(["The cast", "looks:" + s, "%s: every secret colour" % name, "One of each colour, with its Legendary aura.", "looks:" + s])
		else:
			out.append(["The cast", "looks:" + s, "%s: Common, Rare and Epic" % name, "The three looks side by side, each with its aura and trail. The Rare's diamonds and the Epic's stars rise beside it and behind it, never across its face.", "looks:" + s])
	out.append(["The cast", "versions", "Every version drawn (pick the Rare and Epic)", "Spawns all the version concepts of the species chosen above, to compare.", "versions"])
	for s in Species.DATA:
		var own := Wear.ITEMS.keys().filter(func(i): return Wear.only(i) == s)
		if own.is_empty():
			continue
		out.append(["Clothes", "wear:" + s, "%s's own clothes" % Collection.species_name(s),
			"%s, walking and sitting. Do they sit right and follow the head?" % ", ".join(own.map(func(i): return Wear.item_name(i))), "wear:%s:%s" % [s, ",".join(own)]])
	out.append(["Clothes", "hoods", "Hoods hide ears", "Frog hood on kittens, bear hood on rabbits (their ears poke through), dino hood on hedgehogs.", "hoods"])
	out.append(["Clothes", "side_wear", "Glasses and hats from the side", "Run: the hedgehog, turtle, squirrel, otter and unicorn, two of each. One walks in round glasses and a baseball cap: the glasses stay on, over the eye that shows (both eyes on the otter), and the cap sits on its head with the peak forward. One naps in heart glasses and a frog hood: the glasses are on its eye and the hood's opening faces forward, muzzle poking out (the otter wears the sitting hood). When they sit up, everything is the sitting drawing again.", "side_wear"])
	out.append(["Clothes", "kit_dress", "The kitten kit tries on everything", "The kitten kit sits and puts on each item homemade critters can wear, one every 1.5 s: each sits on its own head as on the kitten's, hoods hide its ears, and no species' own item comes.", "dress_kit"])
	out.append(["Clothes", "kit_sheet", "Clothes fit homemade heads (contact sheet reviewed)", "Writes wear_contact_sheet.png (and a .txt naming each item) in Open folder and opens it: every item homemade critters can wear on the kitten's head, then on a wide, a tall and a tiny head. Anything that looks wrong goes on FITS_BADLY in wear.gd.", "wear_sheet"])
	out.append(["Clothes", "shop_close", "The Shop's tiles show the clothes close to", "Each tile of clothes shows the critter's head and neck, wearing it, near enough to tell one clip from another; the tallest hat (the wizard's) is whole, and so are a scarf and a necktie, to their ends. Try each critter at the top, one with long ears and one of your own too.", "open:shop"])
	out.append(["Clothes", "shop_own", "The Shop dresses your own critters", "Open a homemade critter made from shapes or drawn, and press Open the Shop: the Shop shows that critter, its name lit after the game's own, and every tile of clothes shows it in them. Wear one and the critter on the desk puts it on. Picture critters are not listed (they wear nothing); one drawn frame by frame with no head marked says why there is nothing for it.", "open:my_critters"])
	out.append(["Clothes", "wardrobe", "The launch wardrobe, all 84", "On the clothes canvas: mark any to redo.", "url:" + CANVAS])
	for p in Pairs.PAIRS:
		out.append(["Together", "pair:" + p, "Pair: %s" % p.replace("_", " "), "Two critters, the interaction forced once.", "pair:" + p])
	out.append(["Together", "tail_nip", "Two dragons: a tail nip", "Two dragons; one walks over and turns to face the other. They bow, take off with no jump, wind up round each other with a pearl rising between them, and circle it nose to tail; one nips the other's tail: a note says 20 berries, and the berries go up by 20. Then they draw back, breathe on the pearl, it bursts into fireworks in their two colours, and they go home to the clouds where they stood. In play the nip comes about one time in eight.", "tail_nip"])
	out += [
		["The cast", "pop_sounds", "Pop sounds are soft and vary", "Every critter's pop sound three times, a beat apart, at the set volume. Each is soft and rounded (no beep, no hiss), the three differ a little in pitch and loudness, and none cuts off the one before. The dragon, last, has a low rolled \"Rrrow?\" of its own, not the unicorn's chime. Pop two critters quickly: both sounds finish.", "pop_sounds"],
		["Rarity", "auras", "Auras and trails, one of each tier", "A Common, Rare and Epic kitten and a Legendary unicorn. Subtle enough? Still special?", "auras"],
		["Rarity", "toasts", "Sighting notes", "Rare, Epic, Legendary, Rare Hour, a gift, welcome back, a full row. Each critter is whole in its ring, ears and head included, also with Size turned up and with Windows at 150%. The Rare and Epic notes picture and name the critter that came (\"A Dutch rabbit has arrived\", \"A Cygnet duckling has arrived\"), not the everyday one.", "toasts"],
		["Rarity", "collection", "The Collection page", "Common, Rare and Epic per critter; a secret slot per colour for the visitors. Every card names its critter, met or not (a shadow and \"Not yet met\" until then), says Off if it is switched off, and opens that critter's page.", "open:collection"],
		["Rarity", "card_met", "A card shows the critter you met", "Run opens the Collection as somebody sees it who has met only a Calico kitten, a Lop rabbit, and an otter both ways. The cards show the calico, the lop and the everyday otter; everyone else is a shadow. It is only shown: your own Collection is untouched, and is back when you open the page again.", "card_met"],
		["Rarity", "critter_page", "Each critter has a page", "Opened from its card in the Collection (here, the kitten's). Its picture, name and bond; a tile for each version, with its own picture and name once met and a shadow until then (a Legendary visitor's are its colours); what it wears, with Dress up into the Shop on that critter; Call a kitten; then every control the Critters page had: Visits your desk, How often it visits, Speed, Activity, Trail, Pop sound and its play button, and Reset these settings. Back to the Collection, at the top, goes back to its card. There is no Critters page: Size and Opacity are in Settings > Desk, Reset all critters in Settings > App.", "open:critter"],
		["Rarity", "present", "A visitor with a present", "The look and the note (not really given here).", "present"],
		["Rarity", "odds", "The odds feel right", "95% Common, 4% Rare, 0.9% Epic, 0.1% Legendary, rarer the longer you stay. Judge over a day of normal use.", ""],
		["Moving about", "screen", "Critters live on the screen chosen", "Needs two screens. Run moves Settings > World > Screen on to the next screen: within a second every critter out, and the showpieces, are on that screen, as far across and down it as they stood on the old one, drawn at that screen's display scale; the note says how many are on it. New arrivals come on that screen too. Run again for the next screen, and after the last back to the main one. By hand: Settings > World > Screen lists the main screen and each other by where it is; with one screen the row is not shown. Unplug the chosen screen: they come back to the main one, and go back when it is plugged in again. Notes, Settings and the Studio still open on the main screen. screen_test.gd checks the choice and the places.", "screen_next"],
		["Moving about", "walk_in", "Visitors walk in from the sides", "Run: six visitors, one every 1.5 s, each from the left or the right by chance. Every one walks in from the edge of the screen; nobody appears in the middle.", "walk_in"],
		["Moving about", "desktop", "Stay behind windows", "Switches it on with critters out and asks Windows whether they are behind this window (the line above says how many). Then open an app over them: they walk behind it. Show desktop (Win+D) brings them into view; the tray turns it off.", "desktop"],
		["Moving about", "climb", "Climbing the side walls", "The critter chosen above goes up the right wall, then another down the left: head upright, body along the wall. Check every species.", "climb"],
		["Moving about", "throw", "Throwing", "Grab and fling: a good throw crosses the screen; a hard flick throws them out; dizzy after a spin; bumps.", "throw"],
		["Moving about", "put", "One you put down stays there", "By hand: carry a critter to the side and let go with a still hand. It sits, naps and plays there and does not wander off, until you move it, throw it or its visit ends. Throw another over it, or open Settings over it: it comes back to its place after. Run: one walks to a place near the right edge, as if you had put it there, and stays, while the other wanders.", "put"],
		["Moving about", "tickle", "Tickling", "Rub the pointer back and forth over a critter, no buttons: after two back-and-forths it stops and squirms and giggles, and keeps going while you rub. Stroke it as you would a cat, slowly and well past its edges: that counts too. So does one sitting with a friend, which leaves off to giggle. Passing over once does nothing, and one asleep sleeps on. Run makes every critter out giggle once; try every species.", "tickle"],
		["Moving about", "nap", "Napping when you step away", "Everyone settles down, then wakes when you come back.", "nap"],
		["Moving about", "tidy", "Tidy up after a long break", "Step away longer than the setting (default an hour) and come back. Time behind a full-screen film does not count towards it.", ""],
		["Moving about", "rare_hour", "Rare Hour", "Starts it now: the note, and more Rares while it lasts.", "rare_hour"],
		["Moving about", "busy", "Eight at once", "Eight random critters: smooth? Anything clipping?", "eight"],
		["The app", "welcome", "First-run welcome", "The welcome screens as a new player sees them.", "welcome"],
		["The app", "settings", "Settings, every page", "Change things and watch the critters follow.", "open:home"],
		["The app", "sidebar", "The sidebar: the game above, Settings at the foot", "The list is Home, Collection, Behaviour Book, Make your own and Shop. Settings is one row by itself above Spawn now, lit while any of its tabs shows. The card at the top has your berries and the minutes to the next gift (the same as the tray says); spend or earn and the berries change at once, with the page under you left as it is.", "open:home"],
		["The app", "settings_tabs", "Settings is one page with four tabs", "Desk (what was Focus), World, Sound and App (what was System), each holding what its page held. Leave Settings and press its row again: it opens on the tab you left. Whatever opened System before (an update note, Check for updates in Make your own) opens Settings on App.", "open:focus"],
		["The app", "newcomer", "What a new player is told", "Four notes: the first pop, that this one will be right back, that a click sends one home and how to stroke it instead; the second pop, in other words from the first line on, that it has gone home and visits another time, and how to stroke one (both with the critter's own face); nobody is out, when the next one comes and that the Shop is behind the kitten by the clock; the first of an everyday critter. For real the first three come in a player's first hour only (until the first-hour gift): each pop's note once, and the empty desk's twice at most a session. The fourth comes the first time each is met. Then a gift (Early gifts, below) with the tray panel open: its note stands beside the panel, and a click on it opens the Shop.", "newcomer"],
		["The app", "notes_wait", "Notes wait until you open the app", "Run, and go to another app within five seconds. Type there, think, read for a few minutes: no note comes. Come back into this window: a gift's note comes, by itself, and the next one a minute or more later. None comes while one of Settings' own tabs is open. Press Pause and hide with a note showing: it goes with the critters. The last is Rare Hour's, and it comes only while Rare Hour is on. The same after a break long enough for a nap (Settings > Desk): one note as you come back. Spawn now brings its critter's note at once, wherever you are. Then Settings > App > Notifications > Off, and Run again: none.", "notes_wait"],
		["The app", "first_two", "The first two come before their note", "Everybody goes, and two come as after Let them in: both stand well left of the corner where the notes are, and three seconds later one note comes, about the rarer of the two (the first of two Commons). For real this is a player's first hour only. After that each note comes with its critter, but at the start of a session they still stand clear of the corner.", "first_two"],
		["The app", "first_pop", "The first pop comes back", "One critter pops. About two seconds later the same one trots in from the left, clear of the note, stops, hops and looks at the pointer. For real this is the first pop in a player's first hour only; the next one goes home as usual. Nothing is rolled or counted again.", "first_pop"],
		["The app", "empty_desk", "A new player's empty desk", "Everybody goes. The note says the next critter comes in 1 min, and it does, however long it was before (the box on the left counts down). The one after that comes after the usual wait, and those after it up to five minutes later, until the time is paid back, so in the end nobody meets more critters. For real this is a player's first hour only, twice at most a session, and not when critters come in groups on a timer. Try it with a few minutes left to the next one.", "empty_desk"],
		["The app", "new_faces", "A new player's first four are four different critters", "Run: the line above names the first six visitors a brand-new player would get, by the game's own luck. The first four are all different; after that it is luck. Nobody is spawned and your own save is left alone. Rare and Epic visitors count towards the four, Legendary ones don't, and how rare each is does not change.", "new_faces"],
		["The app", "aside", "Critters keep out of your way in the app", "Run puts three critters over the Home page. Rest the pointer on the page: a click goes through a critter to the button under it, and within a few seconds they have walked out and wait beside the window, watching. Take the pointer off the window and they go where they like again, and can be popped and picked up as ever. The same on every page and in the Studio, but not on this page.", "aside"],
		["The app", "updated", "The note after an update", "Run shows both: Updated to this version, and, once, Everyone has been redrawn. For real the second comes in place of the first on the first start with the redrawn critters switched on for everyone, also when the new version was installed by hand; somebody new never gets it. Clicking either opens that version's page on GitHub.", "updated"],
		["The app", "early", "Early gifts", "A new player's first berries: 1,500 at 20 focus minutes, 500 at the first hour, 750 on a second and a third day of focus. Run pays the next one now (the note, the berries in the tray and the Shop); after the fourth it starts again. The tray's Gift in line counts down to the next one.", "early_gift"],
		["The app", "shop", "The Shop", "Dress up, dyes, treats, showpieces, perk clothes. The rail starts with the cheapest clothes (50 berries) and ends with the showpieces. Until you have met a kitten (Start over, to see it), the one in the dressing room is a critter you have met: one that is out now, else the last one you met.", "open:shop"],
		["The app", "shop_mine", "The Shop's Mine filter", "Press Mine above the tiles: only what you own is listed (the clothes that fit this critter, and your showpieces). With nothing owned yet it says so. Buy something and it is there.", "open:shop"],
		["The app", "sound_once", "A critter's sound switch is in one place", "Sound has Pop sounds, Volume and Play through, and no list of critters. Each critter's own switch and play button are on its page, opened from its card in the Collection. Let go of the volume slider: a pop plays.", "open:sound"],
		["The app", "tray_away", "The menu by the clock closes when you click elsewhere", "With the kitten behind the taskbar's arrow: open the menu from there and read it for a while (it stays), then click the desktop, or another app: it closes. Open it again and click the kitten in the flyout: that closes it too. tray_test.gd checks it with a stand-in for Windows.", ""],
		["The app", "tray_berries", "The tray panel always shows your berries", "Click the tray icon: the berry count is in the box whether or not a gift is counting down (and while paused or napping), and the chip beside Spawn a critter says costs and the price. Shop, under Collection, opens the Shop.", ""],
		["The app", "shortcuts", "Shortcuts", "Change the pause keys and set a spawn key in Settings > App; try them from another app.", "open:system"],
		["The app", "paused_card", "Paused, the card on the left says so", "With critters out, press Pause and hide in the sidebar: the card at the top says how many are hiding, not how many are out, and that nobody new comes until you resume, and that your time still counts (towards the next gift). The berries stay. Press Resume critters: it counts them as out again.", "open:home"],
		["The app", "startup", "Start with Windows", "Restart the laptop: does it come back on its own?", ""],
		["The app", "tray_back", "The tray icon comes back with the taskbar", "In Task Manager, right-click Windows Explorer and press Restart: the taskbar goes and comes back, and the kitten is in the tray again, usually within ten seconds, now and then after half a minute, with its picture (sleepy or paused if it was) and in the place you keep it, beside the clock or behind the arrow. A click on it opens the panel. Among the taskbar's buttons there is no kitten (unless Settings is open).", ""],
		["The app", "settings_max", "Settings fills the screen, drawn bigger", "Run: Settings opens on Home and fills the work area of the screen it is on for 4 seconds, with everything drawn bigger (the same design scaled up, the page taking any width left over), then goes back to where it stood; the note says whether it filled the screen, the page fitted and it came back. By hand: the title bar's Maximise button does the same and puts it back; Minimise and Close still work while it is maximised; every page reads well at that size. On a second screen: drag Settings there, press Maximise, and it fills that screen, not the main one. settings_fit_test.gd checks the sizes; the settings tour checks the maximised window against the screen on the built installer.", "settings_max"],
		["The app", "frame_rate", "With Settings open it draws no faster than the screen", "Run: Settings opens for 5 seconds, then closes for 5, and a note says how many frames a second the app drew each time, beside what your screen shows (60, 120, 144). Open, the number should be about the screen's, not several times it; closed, 30 or fewer. Worth a run on each PC with a different graphics card: the test VM draws in software and cannot tell. If the open number is far above the screen's, the app is working the processor for nothing while its windows are open.", "frame_rate"],
		["The app", "second_launch", "Starting the app again opens Settings", "Run: Settings closes and the note a second launch leaves is left; within a second Settings is back, on Home. By hand, installed: with the app running, start Critter Overlay again from the Start menu: Settings opens, and there is still one tray icon and one copy in Task Manager. With Settings already open it comes to the front on the page it was on; minimised, it comes back up. second_launch_test.gd checks the note; the release check's second row checks it on the built installer.", "second_launch"],
		["The app", "tray_settings", "The menu's Settings opens Settings", "Click the tray icon, then Settings: the window opens on the settings (the tab you left; Desk the first time), not on Home. Double-click the icon: it opens on Home.", ""],
		["The app", "frame", "Windows like any other", "Drag Settings by its top to the top of a screen: it fills it. To a side: half the screen. Pull it down from there: back to its size. Two clicks on its top do the same as Maximise. Minimise shrinks it into its taskbar button, and the button grows it back. The same for the Critter Studio, on each screen.", "open:home"],
		["The app", "native", "The Windows helper", "Rename the helper DLL beside the installed exe and start it: Settings > App says start-up, shortcuts and full-screen pause are off. The log's START line says native layer MISSING.", "open:system"],
		["The app", "startover", "Start over", "Settings > App > Start over: everyone leaves, the welcome opens, the Collection and berries are empty, and economy.json.before-start-over sits beside the save.", "open:system"],
		["The app", "report_crash", "After a crash, the next start offers a report", "Run: the crash report opens as it does at the start after a crash: Critter Overlay closed unexpectedly, a box for a note that may stay empty, See what is sent (the whole report: version, screens, settings, the end of the log, with no Windows user name in it), Don't send and Send report. Don't send closes it and nothing goes. By hand, in a build with reports on: Crash the app now, start it again: the report is offered once; start it a third time: it is not offered again. A run ended from Task Manager is not offered. report_test.gd checks what counts as a crash, once per crash, and what a report holds.", "report_crash"],
		["The app", "report_manual", "Report a problem sends what it shows", "Run: Report a problem opens (also Settings > App > Help > Report a problem): Send is off until something is typed; See what is sent shows the note with the rest. Send: Sent. Thank you!, and the report is in the inbox, marked manual, with the note. With no internet: It didn't send, with Try again and Copy the report. Send a test report (below) files one marked test without the window. The settings tour checks the window is on the screen as drawn.", "report_manual"],
		["The app", "help", "Log files and diagnostics", "Settings > App > Copy diagnostics and paste it: the START line, settings and the recent log. Open folder shows the logs.", "open:system"],
		["The app", "size", "Changing the size", "With a Legendary out wearing something, drag Settings > Desk > Size: it keeps its colour and outfit, nothing redraws until let go, and the showpieces resize.", "open:focus"],
		["The app", "v2custom", "v2.0 custom critters", "Upgrade from v2.0 with custom critters: one note says they are back, and they show in Make your own and the Collection. It never shows again.", ""],
		["Homemade critters", "homemade", "Homemade critters walk, sit and nap", "Each switched-on homemade critter walks in (a test one is made if there are none), and one sits. A bob, a lean and a swing of its lower half; breathing when sitting; drag, throw, climb. No aura and no sighting note.", "homemade"],
		["Homemade critters", "my_critters", "Make your own lists every homemade critter and imports a picture", "Every homemade critter is a card in one grid, with its badge (Shapes, Drawn, Animated, Picture) and chips to filter by them; Make a critter offers Use a picture, which imports one. The file window opens in your Pictures folder, then wherever you last picked. The sidebar shows the count, and its Make your own comes back to this grid from any page inside it. Every way shows, in the player build too (3.3.0). Each one's card in the Collection opens it here.", "open:my_critters"],
		["Homemade critters", "import", "Import a critter", "Make your own opens with a made-up photo in the importer: the grey goes at Normal, Gentle and Strong change it, Faces and Size change the walking preview, Keep adds it to the grid and it walks in from the side of the screen, that once; Cancel leaves nothing behind. A critter you drew, animated or were sent walks in the same way when it is kept.", "import_test"],
		["Homemade critters", "carry", "v2.0 custom critters come back", "A made-up v2.0 still and animation are carried over: both appear in Make your own and the Collection. Run again: nothing more comes.", "carry_test"],
		["Homemade critters", "shelf", "The Homemade shelf", "The Collection shows each homemade critter idling, with its name, visits and badge, below the Legendary visitors; Go to Make your own links across.", "open:collection"],
		["Homemade critters", "picture_motion", "A picture critter waddles and squashes as its sliders say", "Run: three copies of the test picture walk in, Waddle and Squash at none (it slides, upright), as before (a little lean and leg swing, a small squash as each foot lands) and lots (a big rock and leg swing, a clear squash and bounce). In Make your own, Use a picture shows Waddle and Squash sliders; letting one go updates the preview, and Keep keeps them.", "picture_motion"],
		["Homemade critters", "homemade_friend", "Bring a friend: a homemade critter meets a cast critter", "Run: the first homemade critter and a critter you've met walk on side by side and, after a second, do a pair together (sniff, stare, bow, groom or sit together, whichever both can). The friend isn't announced or counted in the Collection, and leaves after about 40 s. In the Studio: Save shows Bring a friend to say hello under Send it to my desk now (off by default, hidden when Send is off); the preview's More moves lists every other move the critter has and plays the one picked.", "homemade_friend"],
		["Homemade critters", "manage", "On, off, how often, size, speed, sound, copy, delete", "Click a card in Make your own: switched off, it stops arriving; Constant brings it often; Size and Speed change the next one out; Spawn one now brings one, free; Pop sound borrows a cast sound or adds your own; Change picture renames and resizes it; Make a copy adds \"<name> copy\"; Delete asks first and removes it.", "open:my_critters"],
		["The app", "colour_picker", "Colour picker returns the colour picked", "The picker opens over Settings: a swatch, the square, the hue strip and typing a hex all change the colour; Use this colour shows a note with the same hex as the field, and the colour heads Used lately next time.", "colour_picker"],
		["Homemade critters", "kit:kitten", "Kitten kit walks, sits, naps and blinks like the kitten", "The kitten rebuilt as a side-on kit walks in beside a real kitten, and another sits. Same size, same walk, same face; it naps in the kitten's loaf and blinks. Throw it, let it climb.", "kit:kitten"],
		["Homemade critters", "kit:bare", "Bare kit naps with a body and blinks", "A kit with only a body, head, eyes and two legs: far legs darker behind, sits on its walking body, naps as a melted loaf on the ground (not a floating head), blinks by squashing its eyes. Never swishes a tail or flicks an ear.", "kit:bare"],
		["Homemade critters", "kit:hop", "A hopping kit", "The bare kit with the hop gait: hops like the rabbit, never stops or turns in mid-air.", "kit:hop"],
		["Homemade critters", "kit:otter", "Otter kit sits facing you and walks side-on", "The otter rebuilt as a faces-you kit beside a real otter: sits facing you, walks with its side face, slides on its belly now and then, naps in the otter's loaf.", "kit:otter"],
		["Homemade critters", "kit:oneface", "One-face kit keeps its face while walking", "A faces-you kit with no side face, one ear and no nap drawing: the front face stays on while it plods, the other ear is mirrored, it naps as a melted loaf.", "kit:oneface"],
		["Homemade critters", "kit:duckling", "Duckling kit stands and waddles like the duckling", "The duckling rebuilt as an upright kit beside a real duckling: both wings sitting, the near wing walking, the tuft on a spring, the fluff-up groom, preen and peck with its beak.", "kit:duckling"],
		["Homemade critters", "kit:upright", "Bare upright kit", "Only a body, head, eyes, one leg and one wing, hopping: the far leg darker, the other wing mirrored, walks on its body, naps as a ball.", "kit:upright"],
		["Homemade critters", "kit:slime", "Blobs: the slime bounces", "A legless slime with one antenna: squash, spring and land; naps melted (wider, lower); climbs a wall as a slide; throw and pop it.", "kit:slime"],
		["Homemade critters", "kit:ghost", "Blobs: the ghost floats", "A ghost with no head: hovers 10 to 20 units up with a slow bob in every pose, eyes on its body; throw it and it lands softly and rises again.", "kit:ghost"],
		["Homemade critters", "kit:snake", "Blobs: the snake slithers", "A snake: a side-to-side wave along the ground, tail flicking; never stretches, hunts or scratches.", "kit:snake"],
		["Homemade critters", "kit_import:side", "Template round trip gives the guide critter", "Make your own > Make a critter > Draw in your own app opens with the side-on template: the critter walking is the template's guide kitten, What it can do lists its parts, and Keep adds it as Drawn and opens its page. Run kit_import:front, kit_import:upright and kit_import:blob too.", "kit_import:side"],
		["Homemade critters", "kit_costs", "Missing parts are listed with their cost", "In Draw in your own app, pick a PNG folder with only some layers (copy the template guide, export a few parts): each missing needed part is in red and Keep is off with the reason; each missing optional part says what it costs (\"No tail: no tail swishes\").", "open:my_critters"],
		["Homemade critters", "kit_reload", "Reload picks up a changed file", "Run kit_import:side and wait: four seconds in, the file is saved again and the page says it was brought in again, name and settings kept. On a kept Drawn critter's page, Bring in a new version opens its file again, and Save replaces its drawing.", "kit_import:side"],
		["Homemade critters", "frames_import", "Frame import warns about a loop that doesn't close", "By hand first: Pick a file and choose one GIF of any name: it is the walk, and Worth a look says so. Run: Bring an animation opens with the pixel cat's frames and an odd fifth walk frame: Worth a look says the walk doesn't loop smoothly (and the feet jump); Its moves lists Walk, Sit, Blink and Wave with how fast each plays, and what Nap, Held, Thrown, Land and Climb borrow. Faces, Ground, Step length and the frames-a-second steppers change the critter walking beside it. Keep adds it as Animated; its Change frames opens them again.", "frames_import"],
		["Homemade critters", "homemade20", "Homemade row caps live cards at 12", "Twenty test pictures are made and the Collection opens: in the Homemade row the first 12 cards move, the other 8 show a still picture and come alive when the pointer is over them. Each card says Yours and its kind (Shapes, Drawn, Animated, Picture). Delete the tests from Make your own after.", "homemade20"],
		["Homemade critters", "drop", "Dropping a file opens the right importer", "Run: the upright template is dropped and Make your own opens on its kit page as Upright. By hand: drag a PNG onto a critter (the picture importer), an SVG or zip of layers (the kit page), a .critter file (Install) and a .psd (says it can't be brought in), onto a critter and onto Settings. Critters must still click through where they are see-through.", "drop"],
		["Homemade critters", "share_code", "A code round-trips to the same critter", "Make your own opens on a pasted CRIT1- code: Add Lilac?, the critter walking, Codes don't say who made them, Add and Cancel. Add puts it in the grid as Shapes, From a friend; its page's Share (the page moves down to show it) > Copy code gives a code that adds the same critter again (as Lilac 2). The code is on the clipboard too, to paste into Make a critter by hand.", "share_code"],
		["Homemade critters", "share_file:kit", "Every kind round-trips through a file", "A test kit is saved as a .critter file and opened again: Add Kitten side?, walking, the trust line; Add adds it. Run share_file:frames and share_file:sticker too (the sticker shows decision 5's picture note). A critter's page has Share > Save as a file.", "share_file:kit"],
		["Homemade critters", "dress_pixelcat", "Frame critter with head marks wears a hat that follows its head", "The pixel cat with its head marked walks in and sits in a hat: the hat bobs with its head as it walks, sits on its head when it sits, and is gone while it waves (that clip has no marks). The unmarked pixel cat (the row below) is offered nothing in the Shop.", "dress_pixelcat"],
		["Homemade critters", "kit:pixelcat", "Frame critter walks, sits, naps, plays its act clips, climbs and is thrown", "A pixel cat drawn frame by frame: its walk keeps pace with the ground, it sits and blinks with its own frames, naps on its sit frames, waves now and then (its own clip), and climbs and flies when thrown on its fallbacks.", "kit:pixelcat"],
		["Homemade critters", "own_sound", "Imported sound plays on pop", "A made-up chirp is given to the first homemade critter and played; it walks in: pop it and throw it, and the chirp plays at the set volume (and not at all with Pop sounds off).", "own_sound"],
		["Homemade critters", "kit_pair:sniff", "Homemade critters join generic pairs only", "The kitten kit walks over to a kitten and sniffs. Run kit_pair:sit_together too. In normal use a homemade critter only ever sniffs, stares, bows (if it can stretch), sits together or bumps.", "kit_pair:sniff"],
		["Moving about", "screen", "The display changes", "Run: within 2 s everyone is drawn again where they stood, inside the screen. Then for real on the test VM: change the resolution, move the taskbar, undock.", "screen"],
		["Moving about", "dpi", "Display scale", "At 150% Windows scaling, critters are 1.5x the Size setting and Settings, the tray and notes are drawn larger; on a small screen Settings shrinks to fit.", ""],
		["Moving about", "windows", "Windows used again", "Ten rounds of pops, refills, a pause and a note, then a note with the counts: the windows made during the run stay near the most out at once (a dozen at most, not 40 or more), nothing flashes up mid-screen, and pausing hides everyone. On the VM, GDI objects stay flat over a soak.", "windows"],
		["Moving about", "fullscreen", "A full-screen app", "Play a full-screen video for a minute in timer mode: no critter or showpiece shows over it, none arrive, and they come back after. With two screens, on each one the critters can live on (Settings > World > Screen).", ""],
		["The app", "look", "The look, dark and light", "Run opens Home in the other theme; Run again brings the first back. In both: the window is purple, a group of settings is one soft panel under a plain heading, a button is a fill, and nothing has an outline but what is selected or typed into. Every word reads easily on what it sits on. A critter you have met stands in a purple light (the Collection, its page, the Shop, Make your own); one not yet met is a paler shadow on a flat tile. Home opens on the desk, in its light, each critter named; the sidebar's card pictures the critters out, on every page. A fresh install starts in the dark theme; Settings > App > Theme changes it.", "theme"],
		["The app", "secret", "Secret visitors", "Before meeting a visitor its Collection card is a silhouette with one ? (no colour count); after, its picture is a colour you have met.", "open:collection"],
		["The app", "bank", "Rolls come from focus time", "Settings > App > Copy diagnostics shows the rolls banked: one per 5.5 focus minutes, at most 6. With none banked, arrivals are Common.", "open:system"],
		["The app", "spawnprice", "Spawn now costs berries", "With fewer berries than the price, Spawn now says so and nothing comes; with enough, the price goes and the critter rolls its rarity.", ""],
		["The app", "charm", "The lucky charm", "Put a lucky charm on any critter: diagnostics shows luck 1.5x higher on every roll, once however many wear one.", "open:shop"],
		["The app", "tuning", "Odds and tier ranges", "Only the admin build shows Settings > World > Odds and each critter's Can appear as; the player build has neither.", "open:world"],
		["The app", "saves", "Saves survive damage", "Quit, put junk in economy.json, start again: the Collection comes back from the .bak and the junk is kept as economy.json.corrupt-<time>.", ""],
		["The app", "v2", "Your v2.0 settings carried over", "Rare Hour, behaviour frequency, size, trails, and the old Seen Log in the Collection.", ""],
		["The app", "install", "Installer and update check", "Install over the old copy; Settings > App > Check for updates.", ""],
		["The app", "steam_build", "The Steam build has no updater", "Run makes this session's updater the Steam build's (a download under way stops; nothing is written) and opens Settings > App: Updates says Steam keeps Critter Overlay up to date, with no buttons, and no update note comes. Quit and start again to have the updater back. The Steam build itself (build-v3.ps1 -Steam) is also full, says Steam build in its log's START line, and leaves update.json alone: steam_build_test.gd and tools\\soak\\vm\\steam_check.ps1 check those.", "steam"],
		["The app", "keeps_up", "The Collection's count keeps up, and labels stay off pictures", "With the Collection open, let somebody new walk in (Spawn now, or the cast above): the count beside Collection in the list on the left goes up by itself. Rest the pointer on a card, and on a tile of clothes in the Shop: no label comes up over the picture. In Make your own, a picture being brought in stands at the foot of a small box, not at the top of a tall one.", "open:collection"],
		["The app", "build", "Telling builds apart", "The tray icon's tooltip, About and the sidebar show the full version (3.0.0); the installer's name carries it too. Copy diagnostics shows arrivals and arrivals an hour.", "open:system"],
		["The app", "public", "Which version is public", "The card at the top of this page: what this copy is (Not public, or Public when players have the same version) and the version players have, with when GitHub was asked. Run opens Settings > App: press Check now, come back, and Public now says it was asked just then. It says Not checked yet until GitHub has answered once.", "open:system"],
		["Codes", "code_tab", "The code box has a tab of its own", "Settings > Edition and codes holds the box, what the last Redeem said, the codes this PC holds and, last, the line about the Supporter Pack. With the full edition, the card above says in three ticked lines what it holds (the dragon, every way to make your own, Creator mode) and has a button to Make your own. The Shop's \"Have a code?\" opens it. Settings > App has no Codes section now; Creator stays there, and the tray's Call a critter still opens it.", "open:codes"],
		["Codes", "code_redeem", "Redeem a code", "Run opens Settings > Edition and codes with the test Supporter code pasted. Redeem: the thank-you note, then the Shop shows the moon nightcap, starry capelet and star glasses marked Supporter Pack, the moon cradle puts out, and Royal blue is on offer for owned clothes. About says \"Supporter: thank you.\" Redeem the code again: already redeemed.", "code:supporter"],
		["Codes", "code_wrong", "A code that isn't right", "Run pastes the test code with one letter changed: Redeem says it doesn't look right. Delete a few characters and Redeem again: the same. Nothing unlocks.", "code:wrong"],
		["Codes", "code_creator", "Creator code", "Run pastes the test creator code. Redeem: the note lists 25,000 berries, the director's beret, the Supporter Pack, the full edition and creator mode, and the berries arrive once (quit and relaunch: no more). The beret is in the Shop marked Creator pack; Settings > App has a Creator section and the tray a Call a critter item.", "code:creator"],
		["Codes", "code_later", "A code for a later version", "Forget codes first. Run makes this session's codes forget the full kind, as a version before 3.6.0 would, and pastes the test full code. Redeem: kept and listed as for a newer version, the note says it unlocks after an update, and nothing unlocks now. Quit and relaunch: it is listed as Full edition and unlocks it.", "code_later"],
		["Codes", "code_full", "A full code unlocks the full edition", "Forget codes first. Run pastes the test full code. Redeem: the box says \"Full edition: thank you.\", the note says the dragon is on its way and shows it in the colour that will come (or thanks you, if it has been already), about ten seconds later that dragon flies in from the right, above its own note, which says it came to say thank you, and the code is listed as Full edition, with a Copy button that shows two sheets, and a tick only once it has copied. About says \"Full edition\" (on a Founder's PC it stays \"Founder\"). Quit and relaunch: still full.", "code:full"],
		["Codes", "code_creator_mode", "Creator mode", "Run turns creator mode on (a session creator pack if no code gave it), opens Settings > App > Creator and calls each everyday species in each look: each walks in wearing its outfit, and the Collection and berries don't change. Call more past 25: it says no more can come. Switch Creator mode off: the tray's Call a critter goes. No Legendary visitor can be called.", "creator"],
		["Codes", "code_stay", "Codes stay", "With a creator code redeemed: Start over, quit and relaunch. The pack and creator mode are still there, and the creator berries come once more for the fresh start.", ""],
		["Codes", "code_none", "Without a code", "Run forgets this PC's codes (codes.json.before-forget is kept). No pack item anywhere in the Shop, no Royal blue among the colours, and Settings > Edition and codes has the one line and the link to the pack's page. The Shop's \"Have a code?\" opens Settings > Edition and codes.", "forget"],
		["Codes", "code_real", "A real code", "On the VM: one code from the developer's range of the real batch redeems in the installed player build.", ""],
		["Edition", "edition_free", "Free edition", "Run switches this session to the free edition (edition.json is not written) and opens Settings > App: About says \"Free edition\".", "edition:free"],
		["Edition", "edition_founder", "Founder", "Run switches this session to Founder and opens Settings > App: About says \"Founder\". On a PC that had saves before 3.6.0, the first start wrote edition.json with founder true (Forget the edition, quit and start again to see it decided).", "edition:founder"],
		["Edition", "gate_studio_free", "Free: Studio locked", "Run switches this session to free and asks for the Critter Studio: it does not open, and a note says so. Make a critter's Draw and Bring an animation don't open either.", "gate:studio_free"],
		["Edition", "gate_fourth", "Free: 4th homemade refused", "Run switches this session to free, makes test pictures up to 3 homemade critters and asks for one more: the note says it was refused, with the reason the page shows. Nothing already made goes.", "gate:fourth"],
		["Edition", "gate_studio_full", "Full: Studio opens", "Run switches this session to full and opens the Critter Studio: it comes up as before.", "gate:studio_full"],
		["Edition", "full_only_never", "Free never meets a full-only kind", "Run switches this session to free and picks the next visitor a thousand times (everyday and Legendary): the note says none was a full-only kind (marked \"full\" in species.gd), and how many there are.", "fullonly:roll"],
		["Edition", "lock_make", "Lock: Make a critter", "Run switches this session to free and opens Make your own > Make a critter: Use a picture comes first, under Ready to use now, and works. Build from shapes, Draw in your own app and Bring an animation follow, bright, each with the Full edition chip and See what it does. In the full edition Use a picture is the last of the four, as before. Between the free way and the locked ones a line says one payment opens them (and how much, when the app names the price). Pick a picture: beside \"Want its legs to move?\" is the Full edition chip, which the full edition does not have. Dark first, then switch the theme.", "lock:make"],
		["Edition", "lock_page", "Lock: a locked way, opened", "Run switches to free and opens Build from shapes' lock page: what it is, three starters, Get the full edition and Have a code? (both open the codes tab).", "lock:page"],
		["Edition", "lock_room", "Lock: free keeps 3", "Run switches to free, makes test pictures up to 3 and opens Make your own: a card says free keeps 3 at once, with Get the full edition. Make a copy and a 4th are refused, and nothing is deleted.", "lock:room"],
		["Edition", "lock_edit", "Lock: a drawn critter's Edit", "Run switches to free and opens a drawn (kit) critter's page, making one first if there is none: Bring in a new version carries the chip and opens the lock page.", "lock:edit"],
		["Edition", "lock_collection", "Lock: a full-only kind in the Collection", "Run marks the unicorn full-only for this session (no real kind is until the dragon), switches to free and opens the Collection: the unicorn's card shows its shadow, its name and the Full edition chip, never Not yet met.", "lock:collection"],
		["Edition", "lock_kind", "Lock: a full-only kind's page", "Run opens the unicorn's page as free: a card says it visits the full edition, with Get the full edition (to the codes tab).", "lock:kind"],
		["Edition", "lock_shop", "Lock: a full-only Shop item", "Run marks the first Shop item and the first showpiece full-only for this session and opens the Shop as free: their tiles show the chip where the price would be, and trying it on offers Get the full edition, not Buy.", "lock:shop"],
		["Edition", "lock_creator", "Lock: Creator", "Run switches to free and opens Settings > App: the Creator section is there, bright, with the Full edition chip and Get the full edition; there is no Creator mode switch.", "lock:creator"],
		["Edition", "edition_line", "Edition and codes says the edition", "Run switches to free and opens Settings > Edition and codes: Your edition says Free edition, with Get the full edition (the itch.io page), then the code box as before. Switch the session to Full and Founder on this page: the line says so and thanks the player, with no button.", "lock:codes"],
		["Edition", "founder_thanks", "The Founder thank-you", "Shown once, on a Founder's first 3.6.0 start (the start that writes edition.json). Run shows it now: Thank you for being here early, the full edition is yours for good.", "lock:founder"],
		["Edition", "thank_you_dragon", "The thank-you dragon", "The first time a PC has the full edition (a code, or a Founder's first 3.6.0 start) the dragon flies in from a side about ten seconds later, once, with its sighting note. Run sends it now and leaves edition.json as it is. For the real thing: Forget the edition, quit and start again; it comes, dragon_sent in edition.json turns true, and the start after that brings none.", "lock:dragon"],
		["Edition", "weekly_dragon", "The dragon's weekly visit", "With the full edition (a code or a Founder) the dragon also comes about a week after it was last here, by luck or not: seven days by the clock and five hours at the PC, never in the first five minutes of a start, and not while it or Rarity tiers is switched off. Run sends it now, with its ordinary sighting note (how often it has been seen, not the thank-you), and leaves edition.json as it is. For the real thing: quit, in edition.json set dragon_at to 0 and dragon_hours to 5, start, and wait five minutes; it comes, and both start again.", "lock:dragon_weekly"],
		["Edition", "edition_kept", "Edition kept after Start over", "Note what About says, then Start over, quit and relaunch: About says the same, and edition.json is unchanged (Start over and Reset all never touch it).", ""],
		["The app", "credits", "Credits and notices", "Settings > App > About > Credits and licences lists Godot and its components, both fonts and godot-cpp. THIRD-PARTY-NOTICES.txt sits beside the installed exe.", "open:system"],
		["Homemade critters", "studio_min", "Studio opens at minimum size on a 1366 x 768 screen", "On the VM at 1366 x 768 (100%), and again on a bigger screen at 150%: Run opens the Studio at its smallest, centred. The top bar, the layers, the tool rail, the canvas and the right column all show, nothing cut off or overlapping. It drags by its title, resizes from the corner grip but no smaller, maximises on the screen it is on (the drawing grows to fit) and comes back; the canvas zooms (Ctrl and the wheel, or the buttons: 50% to 400%, a grid from 200%, Fit) and pans (Space and drag, or the middle button). The layers list Every pose, Walking, Sitting, Napping and Extras with 5 needed to walk; the guide kitten switches off.", "studio:min"],
		["Homemade critters", "studio_tools", "The shape tools build the test critter", "Run: the Studio builds a small side-on critter step by step (body, head and cheek, two eyes, legs snapped onto the ground, an ear turned 15 degrees, a curled tail, a nose undone, the sitting pose drawn from walking). Then by hand: each shape button and a click; click, Shift-click and drag-select; scale (Shift keeps the ratio), turn (Shift: 15 degree steps), blob and line points, a box's corner radius; Page Up, Page Down, M, Ctrl+D, Del, the arrows (Shift: 10); Ctrl+C on one layer, Ctrl+V on another; Ctrl+Z and Ctrl+Y. Run studio:front for a blank faces-you critter: on its head and eyes, the other side follows (Symmetry). studio_test.gd checks the doc the script ends with.", "studio_script"],
		["Homemade critters", "studio_starters", "Every starter saves as a kit that walks", "Run: the seventeen starters are each saved as Keep would (each card and its Saved note show the whole face, nose too, the note's picture inside its ring) and sent out, one for every gait: the round cat and floppy dog trot and the bunny hops; the piglet trots, the bear plods, the round mouse scurries, the fox darts, the seal slides, the hamster bounces and the sheep sways (each sits facing you, then walks side-on with its front face); the chick and penguin waddle and the frog hops; the slime bounces, the ghost floats, the jellyfish glides and the snake slithers. Each sits, naps (its automatic nap), blinks and pops. By hand: open the Studio with nothing to build: the Start page shows the eight with their pictures and the four blank bodies; each opens the Builder. starters_test.gd checks each saves and loads.", "studio_starters"],
		["Homemade critters", "studio_builder", "Builder critter arrives, walks, naps and blinks", "Run: the test critter is saved through the Studio's Save (Keep) and walks on, with a toast; a second one arrives asleep. Then by hand in the Studio: recolour a shape (the picker, In this critter, Used lately), Outline and Marking, Blush, the four eyes; the preview follows within a second and Walk, Sit, Nap, Blink and Look around work. Pins (P): drag the back hip; it stops at its dashed box; the preview's leg swings from there; Put every pin back. Make your own (or close) with changes asks first.", "studio_save"],
		["Homemade critters", "studio_edit", "Edit then save updates the critter on screen", "Run: the test critter (saved first if needed) is opened from its shapes.json, its body recoloured and saved over: the ones on the desk fade and come back in the new colour, and its card in Make your own shows it. By hand: Make your own > the critter > Edit shapes opens the Studio on it; change it, Save; Changed since you saved goes.", "studio_edit"],
		["Homemade critters", "studio_quit", "Quit or an update with unsaved Studio work asks first", "Run: the Studio builds the test critter, is minimised with it unsaved, and Quit is pressed as the tray's Quit does. The Studio comes back up and asks Save your changes?, with Stay here, Don't save and Save and quit. Stay here: the app carries on, the critter still open. Quit again from the tray, Don't save: the app quits. By hand, with an update ready: Restart and update asks the same, with Save and update. With nothing unsaved, both go at once. studio_test.gd checks the words, the three answers, and that Quit and Restart and update ask before anything else.", "studio_quit"],
		["Homemade critters", "imp_joints", "Kit page joints drag and the preview follows", "Run: the side-on template on Draw in your own app, then its back hip and tail dragged by script: the dots sit on the art beside the critter walking, the two moved ones are filled, its back leg swings from the new hip and the tail sits where it was put, and Put the joints back is offered. When the file is saved again (four seconds in) the moved joints stay. By hand: drag a dot; it stops at its dashed box; a hip won't go above the neck; for a faces-you template switch Walking and Sitting.", "imp_joints"],
		["Homemade critters", "imp_head", "Where's its head? moves and sizes the hat's ellipse", "Run: the side-on template with clothes on: Where's its head? shows the head with the dashed ellipse moved up and wider, a beanie on it, and Fit again offered. By hand: drag inside the ellipse to move it and the handles to size it; the hat follows; Beanie, Bow and Glasses each sit on it. Keep, then dress the kept critter in a beanie in the Shop: it sits where the ellipse was.", "imp_head"],
		["Homemade critters", "imp_marks", "Frame head marks follow the head between frames", "Run: the pixel cat on Bring an animation with walk frames 1 and 3 and sit frame 1 marked: Where's its head? opens on walk frame 2, the circle dashed (following along), and the stepper steps through all four; frames 1 and 3 are solid; Walk and Sit say head marked, Wave and Blink say shows no clothes. By hand: drag the circle and its handle on a frame (it becomes marked), Unmark, Clear marks. Keep, then dress it in the Shop: the hat bobs with the marks.", "imp_marks"],
		["Homemade critters", "imp_sheet", "A sprite sheet is cut into moves", "Run: a 4 x 2 sheet with seven frames on Bring an animation, cut into the walk (Columns 4, Rows 2, Frames 7), and the same sheet again as Wave: the critter walks with seven frames and Its moves lists Walk and Wave. By hand: Cut a sprite sheet on the Choose step, change Columns to 7 (it says the sheet doesn't split evenly and keeps the sheets), Add another sheet, Remove, and Keep; Change frames opens the sheets again.", "imp_sheet"],
		["Homemade critters", "studio_help", "Studio: every tool has a tooltip, ? lists the shortcuts, the tips show once", "Run: the first-time tour comes back, eight tips, each by what it's about: Welcome over the canvas, Its parts by the layers, Pick a part, then a shape by the tool rail (putting a shape down moves on), Move, resize, turn, Colour it by the colour panel, Watch it as you go by the preview, Joints are done for you by Pins, Save puts it on your desk by Save; Next tip each time, Skip all on all but the last, Got it. Close the Studio and open it again: no tips. Hover every tool, button and chip: each says what it does, the tools and commands with their key. ? (or the ? button, or F1) opens Shortcuts with every key; ? or Esc closes it. The keys work whatever was clicked last: pick a shape, click a colour swatch, Ctrl+Z puts the colour back; click Pins, P goes back to Shapes; they stand aside only while a name or a colour code is being typed (Esc, Enter or a click elsewhere ends that). Esc lets go of the shape and never leaves the Studio, however often it is pressed. Ctrl and plus or minus zoom, Ctrl+0 fits, Ctrl+] and Ctrl+[ bring forward and send back; Ctrl+S on a critter saved before saves at once (the Save button still opens the box, where Enter keeps it). Pick an empty part (the tail): a card offers two or three shapes and puts one where the part goes; Skip hides it. On a blank start, Save looks off, says which parts are missing, and a click lists them, each opening its part. studio_test.gd checks the tooltips, the keys against the panel and the tips against studio.tips_seen.", "studio_tips"],
	]
	out += [
		["New drawings", "drawn_beside", "The new one beside today's", "Run: today's critter on the left, the new one on the right, both walk. Still the same critter? The card above plays any move on both, and its first list picks the kind.", "drawn:beside"],
		["New drawings", "drawn_moves", "Every new move", "Run: the new critter does every move, one after another. Each makes sense on sight; no picture jumps to another; its head does not seem to swell or shrink as it turns.", "drawn:moves"],
		["New drawings", "drawn_heads", "The head as it turns", "Run: the new kitten twice, its old head on the left and its new one on the right. They look about, wash and walk, half a minute in all. The right one's head should not seem to shrink when it looks aside, nor swell when it looks back. If the left one is better, say so: it is one switch.", "drawn:heads"],
		["New drawings", "drawn_perks", "Dances, flies and celebrates", "Run: the new critter does what three of the hats bring. It kneads to the beat; it takes off, stays up with its tail for a propeller, and comes down where it stood; it jumps into the confetti, which starts as it looks up, and swats at a piece.", "drawn:perks"],
		["New drawings", "drawn_scenes", "Every new scene", "Run: two at a time, every scene it has a half of, 26 seconds each, with another of its kind or the kind the scene is for, and the dragon's with it last. Noses meet, paws land, the one that walked over is in front.", "drawn:scenes"],
		["New drawings", "drawn_after", "What they do afterwards", "Run: the kitten and the rabbit's near miss. The kitten misses and washes as if it had meant to; the rabbit, safe, stands up tall and looks back. After a play bow (pick it above) one often chases the other, and they touch noses.", "drawn:scene:near_miss@kitten"],
		["New drawings", "drawn_mouse", "The dragon's smoke mouse", "Run: the new kitten and the dragon. It watches till the dragon breathes out the mouse, backs off when it runs at it, creeps, keeps still with a paw up while the mouse looks round, and lands on it just as it goes up in smoke. Then it sneezes and looks under its paw.", "drawn:scene:dragon_mouse@kitten"],
		["New drawings", "drawn_arrival", "The unicorn's arrival", "Run: a glint high up; it gallops out of it down a road of rainbow, small at first, lands in a ring of stars, stands up with its horn alight and says hello. Its light comes up as it lands. Click through the rainbow: what is behind it gets the click. Catch the unicorn on its way: it is in your hand, the right size, and the rainbow is gone. Each Run is the next colour.", "drawn:arrival"],
		["New drawings", "drawn_campfire", "The panda at the dragon's fire", "Run: the panda sits down by the dragon, shivers, jumps as the fire takes, shuffles up to it, warms its paws and nods off. Its paws stay on the ground and it is clear of the flames.", "drawn:scene:dragon_campfire@panda"],
		["New drawings", "drawn_aurora", "The unicorn rides the rainbow", "Run: it hops on to the dragon's back, rides the loop with its hooves on it, hops off where it got on, turns round and thanks it.", "drawn:scene:dragon_aurora@unicorn"],
		["New drawings", "drawn_looks", "Its three looks", "Run: Common, Rare and Epic. A patch on one side (the calico) stays on that side when it turns round.", "drawn:looks"],
		["New drawings", "drawn_wear", "What it wears", "Run: one sits, one walks, one lies down, each in a hat, a neck thing and glasses, as far as they are drawn for it. They turn with the head, the scarf goes under the chin, and a washing paw passes in front of the hat.", "drawn:wear"],
		["New drawings", "drawn_sword", "The toy sword held", "Run: three wear the toy sword. One sits with it, one walks with it, and the right one puts it down to do something with its paws, then picks it up. Both paws are on the handle and the blade never crosses the face. The unicorn, which has no paws, has it floating in front in the light of its horn. The hedgehog keeps it on its quills when it is on all fours, and tosses it over its head into its paws.", "drawn:sword"],
		["New drawings", "drawn_flop", "The rabbit's flop", "Run: two rabbits go to sleep. The left one lies down as it does today; the right one throws itself on its side, sleeps there and pushes itself up again after about ten seconds. On its own it does this for one nap in four.", "drawn:flop@rabbit"],
		["New drawings", "drawn_water", "The otter's pool and nest", "Run: the new otter dives into a pool and comes up out of it, then makes itself a nest and settles in it. The pool and the sticks are gone when it is done. Run again and pick it up half-way through each: nothing is left behind. By itself it does either only where there is room in front of it.", "drawn:water@otter"],
		["New drawings", "drawn_climb", "Climbing", "Run: one goes up the right wall and lands on the ledge near the top, one goes down tail first. Neither is turned on its side.", "drawn:climb"],
		["New drawings", "drawn_hand", "Picked up and thrown", "Pick a new kitten up: it hangs from its scruff. Let go: it lands on its feet. Throw it: legs out, then dizzy if it spun. Rub it: it laughs.", "drawn:beside:walk"],
		["New drawings", "drawn_time", "Ten new against ten of today's", "Run: about 40 seconds; what a frame costs with ten of each shows under the card above. The new ones should be no dearer.", "drawn:time"],
	]
	out.append_array([
		["Behaviour Book", "book_front", "The book's first page", "Run clears the book, ticks two pages and opens one. Contents: the cover, six chapters with how many are seen, Every page beside the count, cards for what is new and what the critters out now could do, and big faces of the critters met. Filled past half, it gets a row of ways in by stamp; and then, or with seven critters met, every critter in small. Every one opens cards that are what it says. Put my own book back undoes it.", "book:check"],
		["Behaviour Book", "book_way", "The way in from a critter's page", "Run opens the kitten's page. Under its picture: What it does, how many of its pages it has done, and In the Behaviour Book. A click opens the Book on the kitten's own pages. Every critter you have met has it, homemade ones don't, and one not met yet has none.", "book:way"],
		["Behaviour Book", "book_cards", "The cards", "Every page: a card has the picture of its own scene, a shadow if it is not seen yet, and plays it while the pointer rests on it. A chapter, a critter and Seen or Not seen cut them down together, and the head says to what. A card opens its page with the cards small beside it. Back to the cards finds them where they were, and Esc goes back one step at a time.", "book:check"],
		["Behaviour Book", "book_pages", "A page seen, one not, one locked", "A page seen plays its scene by itself and again on Watch again, with its stamp. One not seen is a shadow with how to see it. As the free edition, a page that needs a dragon says so, with Get the full edition.", "book:check"],
		["Behaviour Book", "book_who", "Who did each page", "Run opens The nap, done by the kitten, the rabbit and the otter: under it, Done by, their three faces, and a shadow for everyone still to come. Back to the cards, then the kitten in the row on top: its count is what a kitten did itself, and A good look round, which only the hedgehog has done, is a kitten's shadow, says Not by a kitten yet and has no stamp. Open that: Watch again brings the hedgehog. No berries for any of it. Put my own book back undoes it.", "book:who"],
		["Behaviour Book", "book_notes", "The book's notes", "Run shows a new page's note and one for three stamps. A click on the first opens its page, on the second the page with the best stamp of the three. Each has the page's own words and a picture of who did it. On the desk they come at most every ten minutes, but for the first page ever and Legendary ones.", "book:note"],
		["Behaviour Book", "book_big", "The book grown to 400 pages", "Run copies its pages under made-up names until there are 400, most of them seen. Every page shows two rows of each chapter, and Show all has the rest. It opens, scrolls and turns as fast as today's. Typing part of a name puts the pages of that name first. Put my own book back undoes it.", "book:big"],
		["Behaviour Book", "book_open", "The book while it lies open", "Open an unseen page, click another program, and have its scene done on the desk (Play pair): the page fills in and is still New until you come back to it. Tab to Next and press Enter over and over: the keyboard stays on Next. In Find a page, Esc empties it and Enter opens the first page found.", "book:check"],
		["Behaviour Book", "book_settings", "The book follows the settings", "Switch the panda off, then Pair interactions, then Rarity tiers: each time the page they keep from happening says which setting is in the way, and the front asks for something else. As the free edition its counts leave out the dragon's pages, and a dragon page already seen stays open.", "book:check"],
		["Behaviour Book", "book_seen", "What is seen on the desk is ticked", "Clear the book, then Play pair: when the scene ends, its page is seen. Pause half-way through one, and it is not.", ""],
	])
	return out


# --- Page ------------------------------------------------------------------------------

func build(body: VBoxContainer) -> void:
	_load()
	var c := K.c
	var h := K.vbox(6)
	h.add_child(UI.label("Admin", 32, c.ink, 600, true))
	var sub := UI.label("For auditing the build. Only the admin build has this page; players never get it.", 15, c.ink2, 400)
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	h.add_child(sub)
	body.add_child(h)
	_public = K.margins(_public_card(), 0, 0, 0, 0)
	body.add_child(_public)
	if not w.main.updater.changed.is_connected(_public_again):
		w.main.updater.changed.connect(_public_again)
	body.add_child(K.section("Spawn", _spawn_card()))
	body.add_child(K.section("Moves", _moves_card()))
	if A().drawn_ready():
		body.add_child(K.section("New drawings", _drawn_card()))
	body.add_child(K.section("Pairs, clothes, events", _events_card()))
	body.add_child(K.section("Behaviour Book", _book_card()))
	_audit(body)


# --- Which version is public ---------------------------------------------------------

func _public_card() -> Control:
	# What this copy is, and what players have. The second is the newest
	# release the updater last heard of from GitHub, only read here: nothing
	# on this page asks GitHub.
	var u = w.main.updater
	var asked := int(u._store.get("last_net", 0))
	var s := standing(w.main.VERSION, not OS.has_feature("template"), str(u.release.get("version", "")),
		Pages._when(asked) if asked > 0 else "not known")
	var pill: Control = null
	if s.mark != "":
		var t := Palette.tier("fresh" if s.mark == "Public" else "legendary", K.dark)
		pill = K.pill(s.mark, t.tint, t.ink)
	return K.card([
		K.row("This copy", s.copy_says, UI.label(s.copy, 20, K.c.ink, 600, true), "", pill),
		K.row("Public now", s.public_says, UI.label(s.public, 20, K.c.ink, 600, true))])


func _public_again() -> void:
	# The updater has news (a check is over) while the page is open.
	if is_instance_valid(_public):
		_public.get_child(0).free()
		_public.add_child(_public_card())


static func standing(version: String, source: bool, public: String, asked: String) -> Dictionary:
	# The card's words. public is "" while GitHub has not answered yet. It goes
	# by the version number, so a test copy needs a number of its own.
	var out := {"copy": Updater.version_name(version) + " · admin", "mark": "", "public": "Not checked yet",
		"public_says": "Settings › App › Check now asks GitHub."}
	out.copy_says = "A test copy, only on this PC."
	if public != "":
		out.public = Updater.version_name(public)
		out.public_says = "What players have: the newest release on GitHub. Last asked: %s. Settings › App › Check now asks again." % asked
		if public == version:
			out.mark = "Public"
			out.copy_says = "The same number as the version players have. This copy adds the Admin page."
		elif Updater.newer(version, public):
			out.mark = "Not public"
			out.copy_says = "A test copy, only on this PC. Players do not have it."
		else:
			out.mark = "Older than public"
			out.copy_says = "Players have a newer version than this one."
	if source:
		# The number in the code is the last one set, often a public one.
		out.mark = "Not public"
		out.copy = "From source · admin"
		out.copy_says = "Run from the code on this PC, not from an installer. The code says %s, but it can hold newer work." % Updater.version_name(version)
	return out


func _species_list() -> Array:
	return Species.DATA.keys()


func _looks() -> Array:
	# [label, version, variant] for the Look dropdown.
	var out := [["Tier's own look", "", ""]]
	if Species.is_special(sp):
		out[0][0] = "Random colour"
		for v in Species.variants(sp):
			out.append([Collection.variant_name(v), "", v])
	else:
		out.append(["Common look", "-", ""])
		for v in Admin.versions(sp):
			var used := ""
			for t in ["rare", "epic"]:
				if Species.version_for(sp, t) == v:
					used = " (%s)" % t.capitalize()
			out.append([v.replace("_", " ").capitalize() + used, v, ""])
	return out


func _spawn_card() -> Control:
	var c := K.c
	var v := K.vbox(14)
	var r1 := HFlowContainer.new()
	r1.add_theme_constant_override("h_separation", 10)
	r1.add_theme_constant_override("v_separation", 10)
	var names := _species_list().map(func(s): return Collection.species_name(s))
	r1.add_child(K.dropdown(names, _species_list().find(sp), func(i):
		sp = _species_list()[i]
		look = 0
		if Species.is_special(sp):
			tier = "legendary"
		elif tier == "legendary":
			tier = "common"
		w.rebuild()))
	r1.add_child(K.dropdown(TIERS.map(func(t): return t.capitalize()), TIERS.find(tier), func(i):
		tier = TIERS[i]
		w.rebuild()))
	var looks := _looks()
	look = mini(look, looks.size() - 1)
	r1.add_child(K.dropdown(looks.map(func(l): return l[0]), look, func(i): look = i))
	r1.add_child(K.dropdown(["1", "2", "3", "4", "8"], ["1", "2", "3", "4", "8"].find(str(count)), func(i): count = [1, 2, 3, 4, 8][i]))
	r1.add_child(K.dropdown(["Walking", "Sitting"], 0 if pose == "walk" else 1, func(i): pose = ["walk", "sit"][i]))
	r1.add_child(K.button("Spawn", "bp", "sparkle", false, func():
		var l: Array = _looks()[look]
		A().spawn(sp, tier, l[1], l[2], count, pose)))
	v.add_child(r1)
	var r2 := HFlowContainer.new()
	r2.add_theme_constant_override("h_separation", 10)
	r2.add_theme_constant_override("v_separation", 10)
	r2.add_child(K.button("Every look of it", "bs", "", true, func(): A().spawn_looks(sp)))
	r2.add_child(K.button("Every version drawn", "bs", "", true, func(): A().spawn_versions(sp)))
	r2.add_child(K.button("Clear all critters", "bd", "trash", true, func(): A().clear_all()))
	v.add_child(r2)
	var r3 := K.hbox(18)
	r3.add_child(_check("Hold arrivals", "Nobody new arrives and nobody leaves", A().hold, func(on): A().hold = on))
	r3.add_child(_check("Count in Collection", "Admin spawns record a sighting, pay first finds and show notes", A().count_finds, func(on): A().count_finds = on))
	v.add_child(r3)
	return K.margins(_panel(v), 0, 0, 0, 0)


func _check(text: String, tip: String, on: bool, cb: Callable) -> Control:
	var h := K.hbox(8)
	h.add_child(K.toggle(on, text, cb))
	var l := UI.label(text, 14, K.c.ink, 700)
	l.tooltip_text = tip
	l.mouse_filter = Control.MOUSE_FILTER_STOP
	h.add_child(l)
	return h


func _panel(inner: Control) -> PanelContainer:
	var p := PanelContainer.new()
	var s := K.box(K.c.surface, 20, K.c.line, 2)
	s.set_content_margin_all(18)
	p.add_theme_stylebox_override("panel", s)
	p.add_child(inner)
	return p


func _moves_card() -> Control:
	var c := K.c
	var v := K.vbox(12)
	var r := HFlowContainer.new()
	r.add_theme_constant_override("h_separation", 10)
	r.add_theme_constant_override("v_separation", 10)
	r.add_child(UI.label("%s:" % Collection.species_name(sp), 15, c.ink, 800))
	r.add_child(K.button("Play every move", "bp", "play", false, func(): A().play_moves(sp)))
	var moves: Array = A().moves_of(sp)
	move = mini(move, moves.size() - 1)
	r.add_child(K.dropdown(moves.map(func(m): return m.replace("_", " ")), move, func(i): move = i))
	r.add_child(K.button("Play one", "bs", "", false, func(): A().play_moves(sp, A().moves_of(sp)[move])))
	r.add_child(K.button("Stop", "bq", "pause", false, func(): A().stop_moves()))
	v.add_child(r)
	var now := UI.label("", 14, c.acc_ink, 800)
	w.live["admin_now"] = now
	v.add_child(now)
	var hint := UI.label("The species is the one chosen under Spawn. The critter appears near the middle of the screen; move this window aside to watch.", 12, c.ink2, 400)
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(hint)
	return _panel(v)


func _drawn_card() -> Control:
	# The critters drawn anew (admin.gd, the end): in this build only until they are approved.
	var c := K.c
	var v := K.vbox(12)
	var rows := []
	for i in 3:
		var r := HFlowContainer.new()
		r.add_theme_constant_override("h_separation", 10)
		r.add_theme_constant_override("v_separation", 10)
		v.add_child(r)
		rows.append(r)
	rows[0].add_child(_check("New critters", "Every critter that comes from now on is a new one, if its kind has been drawn anew, after a restart too", A().drawn_on, func(on): A().set_drawn(on)))
	var kinds: Array = A().drawn_kinds()
	if not A().drawn_sp in kinds:
		A().drawn_sp = kinds[0]
	rows[0].add_child(K.dropdown(kinds.map(func(k): return k.replace("_", " ").capitalize()), kinds.find(A().drawn_sp), func(i):
		A().set_drawn_species(kinds[i])
		drawn_move = 0
		drawn_scene = 0
		w.rebuild()))
	var sizes: Array = A().drawn_sizes()
	rows[0].add_child(K.dropdown(sizes.map(func(s): return "Drawn at twice the size" if s == "2" else "Drawn at %s times" % s), sizes.find(A()._drawn().size), func(i): A().set_drawn_size(sizes[i])))
	rows[0].add_child(K.button("Three looks", "bs", "", true, func(): A().run("drawn:looks")))
	rows[0].add_child(K.button("In what it wears", "bs", "", true, func(): A().run("drawn:wear")))
	rows[0].add_child(K.button("Time ten of each", "bs", "", true, func(): A().run("drawn:time")))
	var moves: Array = A().drawn_moves()
	drawn_move = mini(drawn_move, moves.size() - 1)
	rows[1].add_child(K.dropdown(moves.map(func(m): return m.replace("_", " ")), drawn_move, func(i): drawn_move = i))
	rows[1].add_child(K.button("New beside old", "bp", "play", false, func(): A().beside(moves[drawn_move])))
	if A().old_heads():
		rows[1].add_child(K.button("Old head beside new", "bs", "play", false, func(): A().beside(moves[drawn_move], true)))
	rows[1].add_child(K.button("New alone", "bs", "", false, func(): A().play_drawn([moves[drawn_move]])))
	rows[1].add_child(K.button("Every move", "bs", "", false, func(): A().play_drawn(moves)))
	var scenes: Array = A().drawn_scenes(A().drawn_sp)
	rows[2].add_child(K.dropdown(scenes.map(func(m): return m.replace("_", " ")), drawn_scene, func(i): drawn_scene = i))
	rows[2].add_child(K.button("Play scene", "bs", "play", false, func(): A().drawn_scene(scenes[drawn_scene])))
	if A().drawn_sp == "unicorn":
		rows[2].add_child(K.button("Its arrival", "bp", "sparkle", false, func(): A().run("drawn:arrival")))
	var line := UI.label("", 13, c.ink2, 600)
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(line)
	var tick := Timer.new()
	tick.wait_time = 1.0
	tick.autostart = true
	tick.timeout.connect(func(): line.text = "%s. %s" % [A()._drawn().times(), A().drawn_said])
	v.add_child(tick)
	return _panel(v)


func _events_card() -> Control:
	var v := K.vbox(14)
	var r := HFlowContainer.new()
	r.add_theme_constant_override("h_separation", 10)
	r.add_theme_constant_override("v_separation", 10)
	var pairs := Pairs.PAIRS.keys()
	pair_i = mini(pair_i, pairs.size() - 1)
	r.add_child(K.dropdown(pairs.map(func(p): return p.replace("_", " ")), pair_i, func(i): pair_i = i))
	r.add_child(K.button("Play pair", "bs", "play", false, func(): A().pair(Pairs.PAIRS.keys()[pair_i])))
	v.add_child(r)
	var items := _items()
	item_i = mini(item_i, items.size() - 1)
	var r2 := HFlowContainer.new()
	r2.add_theme_constant_override("h_separation", 10)
	r2.add_theme_constant_override("v_separation", 10)
	r2.add_child(K.dropdown(items.map(func(i): return Wear.item_name(i) + ("  (%s)" % Collection.species_name(Wear.only(i)) if Wear.only(i) != "" else "")), item_i, func(i): item_i = i))
	r2.add_child(K.button("Put on every %s" % Collection.species_name(sp).to_lower(), "bs", "", false, func(): A().dress(sp, [_items()[item_i]])))
	r2.add_child(K.button("Undress", "bq", "reset", false, func(): A().undress(sp)))
	v.add_child(r2)
	var r3 := HFlowContainer.new()
	r3.add_theme_constant_override("h_separation", 10)
	r3.add_theme_constant_override("v_separation", 10)
	for e in [["Notes tour", func(): A().toasts()], ["Rare Hour now", func(): A().rare_hour_now()],
			["Everyone nap", func(): A().everyone_nap()], ["Everyone wake", func(): A().everyone_wake()],
			["Throw one", func(): A().throw()], ["A present", func(): A().present()],
			["Climb up", func(): A().climb(sp)], ["Climb down", func(): A().climb(sp, true)],
			["Welcome screens", func(): A().welcome()], ["+10,000 berries", _berries],
			["Dress the kitten kit in everything", func(): A().dress_kit_all()],
			["Make the clothes contact sheet", func(): A().wear_sheet()], ["Dress the pixel cat", func(): A().dress_pixel_cat()],
			["Copy and paste the test critter", func(): A().share_code_test()], ["Import the test template", func(): A().kit_import_test("side")], ["Simulate a drop of the test template", func(): A().drop_test()], ["Import the pixel cat's frames", func(): A().frames_import_test()], ["Export and re-install a test kit", func(): A().share_file_test("kit")],
			["Open Make your own", func(): A().run("open:my_critters")], ["Colour picker test", func(): A().colour_picker_test()],
			["Infinite berries: " + ("on" if w.main.economy.infinite else "off"), _infinite],
			["Open the crash report", func(): A().run("report_crash")], ["Open Report a problem", func(): A().run("report_manual")],
			["Send a test report", func(): A().run("report_send")], ["Crash the app now", func(): A().run("crash")],
			["Open the Studio", func(): A().studio_open()], ["Build the test critter by script", func(): A().studio_script()],
			["Spawn every starter", func(): A().studio_starters()], ["Save the test critter", func(): A().studio_save()],
			["Edit and save the test critter", func(): A().studio_edit()], ["Quit with unsaved Studio work", func(): A().studio_quit()],
			["Drag the test template's joints", func(): A().kit_joints_test()], ["Adjust the test template's head", func(): A().kit_head_test()],
			["Mark the pixel cat's head", func(): A().frame_marks_test()], ["Cut the test sprite sheet", func(): A().sprite_sheet_test()],
			["Show the Studio tips again", func(): A().studio_tips_again()]]:
		r3.add_child(K.button(e[0], "bs", "", true, e[1]))
	v.add_child(r3)
	# Codes (codes.gd): packs for this session only, and forgetting this PC's codes.
	var r4 := HFlowContainer.new()
	r4.add_theme_constant_override("h_separation", 10)
	r4.add_theme_constant_override("v_separation", 10)
	var codes = w.main.codes
	for p in [["supporter", "Supporter Pack"], ["creator", "Creator"]]:
		var pack: String = p[0]
		var on: bool = codes.session.has(pack)
		r4.add_child(K.button("%s: %s" % [p[1], "on" if on else "off"], "bs", "", true, func():
			A().set_pack(pack, not on)
			w.rebuild()))
	r4.add_child(K.button("Forget codes", "bq", "reset", true, func():
		A().forget_codes()
		w.rebuild()))
	v.add_child(r4)
	# The edition (edition.gd): for this session only, and forgetting this PC's.
	var r5 := HFlowContainer.new()
	r5.add_theme_constant_override("h_separation", 10)
	r5.add_theme_constant_override("v_separation", 10)
	var ed = w.main.edition
	var picks := [["", "Edition as saved"], ["free", "Free"], ["full", "Full"], ["founder", "Founder"]]
	r5.add_child(K.dropdown(picks.map(func(p): return p[1]), maxi(picks.map(func(p): return p[0]).find(ed.session), 0), func(i):
		A().set_edition(picks[i][0])
		w.rebuild()))
	r5.add_child(K.button("Forget the edition", "bq", "reset", true, func():
		A().forget_edition()
		w.rebuild()))
	v.add_child(r5)
	return _panel(v)


func _book_card() -> Control:
	var r := HFlowContainer.new()
	r.add_theme_constant_override("h_separation", 10)
	r.add_theme_constant_override("v_separation", 10)
	var pages := Book.pages()
	r.add_child(K.dropdown(pages.map(func(p): return p.name), book_i, func(i): book_i = i))
	for e in [["Tick it", "tick"], ["Tick it at its best", "best"], ["Tick every page", "all"],
			["Clear the book", "clear"], ["Put my own book back", "back"], ["Its notes", "note"], ["Make it 400 pages", "big"]]:
		r.add_child(K.button(e[0], "bs", "", true, func(): A().book(e[1], Book.pages()[book_i].id if e[1] in ["tick", "best"] else "")))
	return _panel(r)


func _infinite() -> void:
	A().set_infinite(not w.main.economy.infinite)
	w.rebuild()


func _berries() -> void:
	A().give_berries(10000)
	w.rebuild()


func _items() -> Array:
	var out := Wear.ITEMS.keys()
	out.sort_custom(func(a, b): return Wear.item_name(a) < Wear.item_name(b))
	return out


# --- The audit -------------------------------------------------------------------------

func _audit(body: VBoxContainer) -> void:
	var c := K.c
	var all := checks()
	var done := 0
	for ch in all:
		if audit.items.get(ch[1], {}).get("verdict", "") != "":
			done += 1
	var head := K.hbox(12)
	var t := K.vbox(4)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.add_child(UI.label("Audit, round %d" % int(audit.round), 26, c.ink, 600, true))
	t.add_child(UI.label("%d of %d checked. Notes save as you type." % [done, all.size()], 13, c.ink2, 600))
	head.add_child(t)
	head.add_child(K.button("Copy for Claude", "bp", "copy", true, func():
		DisplayServer.clipboard_set(_markdown())
		w.notice("Copied", "The audit is on the clipboard. Paste it into the chat with Claude.")))
	head.add_child(K.button("Open folder", "bs", "box", true, func(): OS.shell_open(ProjectSettings.globalize_path("user://"))))
	head.add_child(K.button("New round", "bq", "reset", true, func():
		w.confirm("Start round %d?" % (int(audit.round) + 1), "This round's answers are kept in audit-round-%d.json, and every check starts blank again." % int(audit.round), "Start", func():
			_save_as("user://audit-round-%d.json" % int(audit.round))
			audit = {"round": int(audit.round) + 1, "items": {}, "ideas": ""}
			_save()
			w.rebuild())))
	body.add_child(head)

	var groups := {}
	var order := []
	for ch in all:
		if not groups.has(ch[0]):
			groups[ch[0]] = []
			order.append(ch[0])
		groups[ch[0]].append(ch)
	for g in order:
		var rows := []
		for ch in groups[g]:
			rows.append(_check_row(ch))
		body.add_child(K.section(g, K.card(rows)))

	var ideas := TextEdit.new()
	ideas.text = audit.ideas
	ideas.placeholder_text = "Anything else: ideas from playing around, things that bugged you, what you would add."
	ideas.custom_minimum_size.y = 140
	ideas.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	ideas.add_theme_font_override("font", UI.font(600))
	ideas.add_theme_font_size_override("font_size", 14)
	ideas.text_changed.connect(func():
		audit.ideas = ideas.text
		_save())
	body.add_child(K.section("Ideas and anything else", ideas))


func _check_row(ch: Array) -> Control:
	var c := K.c
	var id: String = ch[1]
	var entry: Dictionary = audit.items.get(id, {"verdict": "", "note": ""})
	var v := K.vbox(8)
	var top := K.hbox(12)
	var text := K.vbox(3)
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var title := UI.label(ch[2], 15, c.ink, 800)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # or the longest makes the whole page wider than the window
	title.custom_minimum_size.x = 200
	text.add_child(title)
	var how := UI.label(ch[3], 12, c.ink2, 400)
	how.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	how.custom_minimum_size.x = 200
	text.add_child(how)
	top.add_child(text)
	if ch[4] != "":
		var b := K.button("Run", "bs", "play", true, func(): _run(ch[4]))
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		top.add_child(b)
	for vd in VERDICTS:
		var key: String = vd[0]
		var chip := K.chip(vd[1], entry.verdict == key, func():
			var e: Dictionary = audit.items.get(id, {"verdict": "", "note": ""})
			e.verdict = "" if e.verdict == key else key
			audit.items[id] = e
			_save()
			w.rebuild())
		chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		top.add_child(chip)
	v.add_child(top)
	var note := LineEdit.new()
	note.text = entry.note
	note.placeholder_text = "What is wrong, or the idea"
	note.add_theme_font_override("font", UI.font(600))
	note.add_theme_font_size_override("font_size", 13)
	note.text_changed.connect(func(t):
		var e: Dictionary = audit.items.get(id, {"verdict": "", "note": ""})
		e.note = t
		audit.items[id] = e
		_save())
	v.add_child(note)
	return K.margins(v, 20, 14, 20, 14)


func _run(action: String) -> void:
	A().run(action, sp)


# --- Saving ------------------------------------------------------------------------------

func _load() -> void:
	if _loaded:
		return
	_loaded = true
	if FileAccess.file_exists(SAVE):
		var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE))
		if typeof(d) == TYPE_DICTIONARY:
			audit.merge(d, true)


func _save() -> void:
	_save_as(SAVE)
	var f := FileAccess.open(NOTES, FileAccess.WRITE)
	if f != null:
		f.store_string(_markdown())


func _save_as(path: String) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(audit, "  "))


func _markdown() -> String:
	var lines := ["# Critter Overlay audit, round %d" % int(audit.round), "",
		"Build %s, %s." % [w.main.VERSION, Time.get_datetime_string_from_system(false, true)], ""]
	var group := ""
	for ch in checks():
		if ch[0] != group:
			group = ch[0]
			lines += ["", "## " + group, ""]
		var e: Dictionary = audit.items.get(ch[1], {})
		var vd: String = e.get("verdict", "")
		var mark: String = {"pass": "PASS", "fix": "FIX", "idea": "IDEA"}.get(vd, "not checked")
		var line := "- [%s] %s" % [mark, ch[2]]
		if str(e.get("note", "")).strip_edges() != "":
			line += ": " + str(e.note).strip_edges()
		lines.append(line)
	if str(audit.ideas).strip_edges() != "":
		lines += ["", "## Ideas and anything else", "", str(audit.ideas).strip_edges()]
	return "\n".join(lines) + "\n"
