# Editions: free and full

Status: **direction, Founders, the faster schedule and the free/full line
agreed with the developer on 2026-12-06. Nothing is built; the rest are
proposals until each is decided** (section 7). This is a first pass. It gets a second, closer look
before any code is written.

## 1. The direction

- **Critter Overlay stays free to download.** The free edition is a complete,
  good game, and it is the one on GitHub and itch.io. On Steam it is the demo.
- **The full edition costs $4.99 (£4.99), paid once and kept for good.** It is
  sold on Steam and as a code on itch.io.
- **Looks are sold as extras later:** the Supporter Pack and seasonal packs,
  as Steam DLC and as codes.
- **Nothing is sold that touches the game's rules.** That means no berries,
  luck, skips or anything random. Berries are only ever earned, and nothing
  is ever taken away.
- **Both editions have the same app and the same windows.** What the full
  edition adds is visible in the free one, marked locked, with one line on
  how to unlock it. The locked parts are the advert.

## 2. How free and paid live together

**The question:** if the full edition is on GitHub, it isn't paid. So what
stops a Steam visitor from downloading the free copy instead?

**The answer used across the genre: the free download is a different
product, not the same game for free.** Free is the taster, and full has the
things worth $5. Someone who finds the game on Steam and fetches the free
copy has the free edition, with the full one's features locked in front of
them. Steam is fine with that, as it is with any demo. What Steam would mind
is the *same* content for free elsewhere, since that gives Steam buyers a
worse deal.

**How the unlock works: three options.**

| | How | For | Against |
|---|---|---|---|
| **A. One app, unlocked (recommended)** | The same build everywhere. An edition flag opens the full features. The Steam build ships with the flag on. On itch, a new code kind ("full", one of the spare kinds 3 to 13) turns it on, through the codes system that already sells the Supporter Pack. | Little new code. The GitHub updater keeps working for the free edition and itch buyers, and the Steam build only turns it off. Buying on itch is a paste, not a reinstall. | The source is public, so a determined person could build an unlocked copy. |
| B. Open core | The paid features live in a private repository, built only into the full edition. | Paid code isn't public. | Two repositories, a harder build, and the Studio already lives in the public one. |
| C. Make the repository private | Free-edition releases move to a public releases-only repository, or to itch alone. | Stops casual building from source. | The updater reads GitHub releases. CI minutes stop being free. The project loses its "public repo" openness. |

**On piracy.** Any $5 PC game can be copied. GDScript can be pulled out of a
shipped Godot game whichever option is used. The people who pay are the ones
who would rather pay $5 than fiddle, and this audience is mostly those people.
The codes plan already accepted this for the Supporter Pack (a shared code
works for anyone). Option A keeps the effort where it earns. Revisit C only
if unlocked copies are actually seen in the wild.

**What it touches:**

- **The updater.** The Steam build doesn't self-update, because Steam does it.
  This is a discuss-first area.
- **A Steam export preset**, with feature tag `steam`, like the admin preset.
- **Steam DLC needs Steamworks** (GodotSteam or similar) to check what a Steam
  player owns. That is a new dependency, also discuss-first. Without it, Steam
  can sell only the base game. Packs would then be itch codes, or the Steam
  build would need another way to receive a code.

## 3. What each edition has

The closer pass, done 2026-12-06 against 3.3.2. **Agreed with the developer
on 2026-12-06**, with one addition: some new Shop items are full-only (3.6).

### 3.1 The test

Each feature the player can see or use is scored from 1 (low) to 3 (high)
on four questions:

- **Draws in:** does it bring people in? It shows in clips, or it delights in
  the first session.
- **Daily:** does it give a reason to keep the app running day after day?
- **Wanted later:** is it something a player who already loves the game asks
  for? That is what someone pays $5 for.
- **Lock cost:** how much would locking it hurt? It might break other
  features, feel petty, or take back something people had.

**The rule:** a feature goes in **full** only when *Wanted later* is high and
both *Draws in* and *Lock cost* are low. Everything else stays **free**.
Free has to sell the game. Full has to sell the next step.

### 3.2 The scores

| Feature (as of 3.3.2) | How much | Draws in | Daily | Wanted later | Lock cost | Edition |
|---|---|---|---|---|---|---|
| Everyday species | 8 species, with Rare and Epic versions: 24 looks | 3 | 3 | 1 | 3 | Free |
| Legendary visitors, with secret colours | 2, the unicorn and the golden kitten | 3 (the best clip hook) | 3 | 1 | 3 | Free |
| The focus economy: berries, luck, session gifts, early gifts, welcome-backs, Rare Hour, banked rolls | complete | 1 | 3 | 1 | 3 | Free |
| Collection | 34 slots | 2 | 3 | 1 | 3 | Free |
| Shop, as it is at the split | 84 clothes, 7 dyes, treats, 3 showpieces, 4 perks | 2 | 3 | 2 | 3 | Free, for good |
| Pairs, behaviours, tickling, drag, throw, climbing | 10 pairs | 3 | 2 | 1 | 3 | Free |
| Spawn now (30 berries) | | 1 | 2 | 1 | 2 | Free |
| Comfort settings: size, opacity, focus pacing, full-screen pause, day and night, sound, Stay on the desktop, shortcuts | 9 pages | 1 | 2 | 1 | 3 (petty if locked) | Free |
| Per-species controls: visit weight, speed, activity, trail | 10 species | 1 | 1 | 2 | 2 | Free |
| **Make: Use a picture** | | 2 ("my cat on my desktop") | 2 | 2 | 3 (v2.0 had it free) | Free, within the homemade limit |
| **Opening shared critters** (`.critter` files, shape codes) | | 3 (spreads from friend to friend) | 1 | 2 | 2 | Free, within the homemade limit |
| **Make: Build from shapes** (the Critter Studio) | 17 starters, 4 bodies | 1 | 1 | 3 | 1 (Founders keep it) | **Full** |
| **Make: Draw in your own app** | 4 templates | 1 | 1 | 3 | 1 | **Full** |
| **Make: Bring an animation** (GIF, APNG, sheets, Aseprite) | | 1 | 1 | 3 | 1 | **Full** |
| **More than 3 homemade critters** | | 1 | 1 | 3 | 1 | **Full** |
| Clothes on homemade critters, their own pop sound | | 1 | 1 | 2 | 1 | Free, within the homemade limit (changed 26 December 2026) |
| **Editing a shared critter** (opens the Studio) | | 1 | 1 | 2 | 1 | **Full** |
| **Creator mode** (call critters in on cue) | today: creator codes only | 1 | 1 | 2 (streamers) | 1 | **Full** (creator codes give full) |
| **New species from the split on**, with their versions | none yet; plan 2 for launch | 2 | 3 | 3 | 1 (never had them) | **Full** |
| **New Shop items from the split on** | the launch wardrobe: about 12 clothes and 1 showpiece | 1 | 2 | 2 | 1 | **Some full** (3.6) |
| Supporter Pack and seasonal packs | 1 pack | 1 | 1 | 2 | 1 | Sold separately to both |

### 3.3 What it adds up to

- **Free:** the whole cast, the whole Collection and the whole Shop. That is
  10 of 10 species, 34 of 34 Collection slots and 84 of 84 Shop clothes. Add
  the whole focus loop, every pair, and 1 of the 4 ways to make a critter.
  Free players can have up to **3 homemade critters** at once, pictures and
  shared ones together. A free player can play for months and never be
  stopped by a lock.
- **Full** adds two things:
  - **Making:** the other 3 ways to make a critter, unlimited homemade
    critters with clothes and sounds, editing shared ones, and creator mode.
  - **More:** every species added from the split on, and the more detailed
    Shop items and the clothes made for those species (3.6).
- **Full grows and free stays put.** Each new species goes into full, so the
  gap widens a little with every release. Free still gets every fix.

**Is full worth $5 on day one?** Making alone sells to makers, and nobody
knows yet what share of players that is. The two launch species (six
Collection slots) and the wardrobe give everyone else a reason. Without them
the line is weak. So **two new species are part of the launch, not a
nice-to-have** (decision 5). Decided 2026-12-15: they are **a dragon, the
first mythical Legendary** (the Legendary tier is for mythical creatures
from now on), **and one new everyday species**; unlocking full brings the
dragon for one visit (`docs/split-build-plan.md`, step 7).

### 3.4 How locks look

The developer's rule: **the app looks the same in both editions; a locked
thing is visible, marked, and explains itself when opened.** Locks show only
where the player goes to use the thing. There are no pop-ups, no timers and
no reminders.

| Where | In the free edition |
|---|---|
| My critters › Make a critter | All four cards. "Use a picture" works. The other three carry a "Full edition" chip and open a page showing what they do: a Studio starter walking, the template, a frame critter. The page has one button, *Get the full edition* (Steam, or itch with "Have a code?") |
| My critters, adding a 4th homemade critter | A note: free keeps 3 at once. Remove one, or get the full edition. Nothing is ever deleted |
| A shared critter's Edit button | Locked chip. Opening and adding still work |
| Collection | Full-only species have their rows, shown as silhouettes with a lock and their name |
| Shop | Full-edition wardrobe tiles show a lock where the price would be |
| System › Creator | Visible, locked |
| About | "Free edition", "Full edition" or "Founder" |

**How a lock is drawn and where its button leads (proposed 2026-12-11 with
the UI update; awaiting the developer's yes).** Picture 10 in
`design/ui-3.5/layouts.md`:

- One chip everywhere: a small padlock and the words "Full edition", in the
  quiet purple the app uses for tags. No red and no greyed pictures.
- The chip sits on the thing itself, in the places the table lists. A locked
  card stays as bright as the free one beside it, and its button reads "See
  what it does".
- Opened, a lock is a page of its own showing the thing working, with one
  button, *Get the full edition*.
- That button, and every "Have a code?", leads to one place named **Edition
  and codes**: the edition line, the Steam and itch links, the code box and
  the packs. In the layout picked for 3.5.0 it is a tab of the new Settings
  page. 3.5.0 ships it as "Codes and packs" (the editions do not exist
  yet); 3.6.0 adds the edition line and the name.
- In the Collection a full-only kind shows a silhouette, the chip and its
  name, so it is never mistaken for a kind not yet met.

The drawing itself (sizes, corners, colour values) is settled with the rest
of the look in `design/ui-3.5/`.

**A choice to make, about the Supporter Pack.** Its items stay *out* of the
Shop until owned (codes plan, D33). The developer's lock rule shows things
locked instead. Either keep both rules (full is a tier of the game, a pack
is an extra), or show pack items locked too.

### 3.5 Each lock also needs

- an Admin control to switch the edition (free, full, Founder) and an audit
  row for each lock (the Admin rule in CLAUDE.md);
- tests that free can't save a 4th homemade critter or open the Studio, that
  full can, and that a Founder keeps everything;
- the settings tour on the VM, walking the locked pages too.

### 3.6 Shop items from the split on

Agreed 2026-12-06: the Shop keeps growing for both editions, but some new
items are full-only.

- **The 84 clothes at the split stay free for good.** Nothing a free player
  can buy today is ever locked later.
- **Full-only:** the more detailed items (animated, layered, or with their
  own effect), and clothes made for the full-only species.
- **Free:** simpler everyday items, so the free Shop doesn't feel frozen.
  Each new set is split when it is made; a fair guide is about half and half.
- Each item carries its edition in the wear table (`godot/wear.gd`), so the
  Shop, the Admin page and the tests read it from one place. Full-only tiles
  show a lock where the price would be (3.4); bought items are never taken
  away.
- Paid packs (the Supporter Pack, seasonal packs) are separate: both
  editions can buy them.

## 4. Prices and what is sold

| Item | Price | Where | Notes |
|---|---|---|---|
| Full edition | $4.99 / £4.99 | Steam (the game), itch (a code) | Launch discount 10 to 20% on Steam. The same price in both places |
| Supporter Pack | $3.99 to $4 | itch (a code, live now), Steam DLC | Looks only. Rusty's Retirement's sold to 11% of buyers |
| Seasonal packs | $1.99 to $2.99 each | Steam DLC, itch codes | Looks only. On sale for a season, then kept in the catalogue. Never random |

Not sold, ever: berries, luck, skips, Rare Hour, paid random items,
subscriptions, ads.

## 5. Founders: players who already have the game

**Decided (2026-12-06): everyone who has the game before the split keeps the
full edition, free, for good.** They came early, so they get special
treatment. It also keeps "nothing is ever taken away" true: the Studio has
been free since 3.3.0.

How it has to work, to be built with the split:

- **Who counts.** On its first launch, the first version with the split looks
  for a save from before it: economy, settings or codes, or v2.0 data it would
  import. If it finds one, that PC is a Founder. A fresh install from then on
  starts as the free edition.
- **Kept like a purchase.** The Founder mark goes in a file of its own, like
  `codes.json` (codes plan, "Where it is kept"), so it survives Start over,
  Reset all and going back a version. It is never in `economy.json`.
- **Seen.** A one-off thank-you note on the first launch. "Founder" in About,
  next to the Supporter line. Full features unlocked with no code.
- **Tested.** Tests that the split needs:
  - an old save gets Founder;
  - a fresh install doesn't;
  - Start over keeps Founder.

  The VM release check gets the same: the previous release with a player's
  data updates itself and comes up as a Founder.
- **Creator codes** grant full too, including ones already given out, since
  creators need the Studio to make videos.
- **The weak spot.** Someone could copy an old save folder, or install an old
  version first, to become a Founder. That's acceptable for $5. There is no
  install date in the saves to check instead.

A player on an old version who updates months later is still a Founder,
because their save predates the split. That is intended.

## 6. Schedule

Faster, as the developer asked (2026-12-06). The anchor is Steam's
**Desktop Companion Fest, 14 to 18 January 2027**: a themed fest for "games
that sit on your desktop and keep you company". Coming Soon games and demos
are welcome in themed fests ([Steamworks events](https://partner.steamgames.com/doc/marketing/upcoming_events?l=english)).
The opt-in is at `partner.steamgames.com/optin/sale/desktop_companion_2027`.
Its deadline wasn't readable on 6 Dec: check it first.

Steam's fixed waits:

- 30 days from paying the $100 app fee before anything can be released
  ([Steamworks onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding)).
- A Coming Soon page live for at least two weeks before release
  ([Coming Soon](https://partner.steamgames.com/doc/store/coming_soon)).
- Store page review, which is running slow: Valve cancelled the February
  2027 Next Fest over its review backlog.

**The release order (decided 2026-12-11).** Three releases, one job each:

- **3.4.0, out on 11 Dec:** polish only (Report a problem, the screen
  picker, fixes). It has no split in it, so everyone who installs it is a
  Founder (section 5).
- **3.5.0, before Christmas:** the UI update. Planned on 11 Dec as "a new
  look for the screens the game has, not a rearrangement of them". The map
  made that day (`design/ui-3.5/map.md`) showed the faults are in where
  things live, which a new look would not fix, so 3.5.0 is the layout first
  and then the look. Of three candidates the developer picked the largest
  the same day: the settings go behind one Settings row, and each critter
  gets one page, reached from the Collection (`design/ui-3.5/layouts.md`;
  the build order is in `design/ui-3.5/build-plan.md`). It leaves nothing
  to spare before Christmas. Each step lands on `main` as it is built, so
  the 3.6.0 work has the new layout whether or not 3.5.0 is out.
- **3.6.0, on 4 Jan:** the split. This plan called it 3.4.0 until 11 Dec.

The UI update comes first for two reasons. The split adds screens of its
own (the locks, the Founder note), and they should be drawn once, in the new
look. And players will have used the look before the Steam demo shows it.
The risk is time: two releases in three weeks, over the holidays. If the UI
update runs late, that is the developer's call: make it smaller, or move it
after the split.

**Steam's dates (2026-12-11):** Steam's checks on the new account were still
running on 11 Dec, and the store page can't be sent until they clear. The
store page and fest rows below move to that day (see "If the fest is
missed"). The release order doesn't depend on Steam: 3.6.0 and the itch
sale need no store page.

| When | What | Who |
|---|---|---|
| **This week (to 13 Dec)** | Create the Steamworks account, pay the $100 fee, and finish the identity, tax and bank checks. This starts the 30-day clock. Check the Desktop Companion Fest opt-in deadline. Decide the rest of section 7 (the closer pass on section 3 is done and agreed) | Developer |
| 11 to 23 Dec | **The UI update, 3.5.0:** the design session, the approved design saved under `design/`, the build, and the release | The developer designs with Claude; Claude builds |
| 13 to 23 Dec | Build the split as 3.6.0: the edition flag, the locked-but-visible UI, Founders (section 5), the "full" code kind, and the Steam export preset. Marketing makes the capsule art, screenshots and the trailer | Claude, with the developer's go on each discuss-first part |
| **14 to 16 Dec** | Submit the store page for review as Coming Soon, without the trailer (it isn't needed for Coming Soon and follows when ready). Since 3 Nov Valve's pre-release checks take up to 12 business days: sent on 15 Dec the page goes live around 4 Jan; sent on 20 Dec it would be about 7 Jan, a week before the fest. Opt in to Desktop Companion Fest as soon as the game exists in Steamworks | Developer submits; Claude drafts the page |
| late Dec to early Jan | The Coming Soon page goes live, and every clip says "wishlist on Steam". 3.6.0 ships to everyone (Founders keep full). **The full edition goes on sale on itch** ($4.99 code). The Steam demo (the free edition) is submitted | |
| **14 to 18 Jan 2027** | **Desktop Companion Fest**, with the Coming Soon page and the demo | |
| Feb 2027 | Count wishlists. Add the Supporter Pack as Steam DLC (needs Steamworks, decision 4). Make one or two new species for full | |
| **early Mar 2027** | **The Steam launch**, before the Spring Sale (18 to 25 Mar, [PC Gamer](https://www.pcgamer.com/games/steam-reveals-all-the-sale-dates-and-themed-events-for-the-first-half-of-2027/)). **Gate:** about 7,000 wishlists. Short of that, stay Coming Soon, register for **Next Fest, 14 to 21 Jun 2027** (by 25 Apr, [Steamworks](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest/june_2027)), and launch after it | Decided by the developer on the wishlist count |
| after launch | One seasonal pack a season, the first in spring. Translations, if Steam's traffic shows Asian interest. The Workshop, if makers ask for it | |

**The developer's dated steps** (in the developer's calendar since
2026-12-06; Claude does the building and drafting between them):

| Date | Step |
|---|---|
| 7 Dec (by 13 Dec at the latest) | Open the Steamworks account, pay the $100 fee, finish the identity, tax and bank checks. Check the fest opt-in deadline |
| 10 Dec | Decide the open questions in section 7, so the build can start on 13 Dec |
| 15 Dec (14 to 16 Dec) | Submit the store page (Claude drafts it) as Coming Soon, without the trailer. Opt in to the fest as soon as the game exists in Steamworks |
| 4 Jan | Check the page is live. Approve the 3.6.0 release (the split). Put full on sale on itch. Submit the Steam demo |
| 14 to 18 Jan | The fest |
| 1 Feb | Count wishlists. Set up the Supporter Pack as Steam DLC |
| 1 Mar | The launch decision: about 7,000 wishlists, or wait for June |
| 20 Apr | Only if not launched: register for June Next Fest (closes 25 Apr) |

**If the fest is missed:** the store page review may not clear in time, or
the opt-in may close before the page is live. The rest still holds. The page
goes up when it clears, and the launch gate moves to June's Next Fest.

**What to measure along the way:**

- Steam wishlists a day, from the page going live.
- itch downloads and conversion to the full code, from 3.6.0.
- How many free players open the locked parts.

The last one needs a decision: the only network use today is the update
check, and privacy is a stated promise.

## 7. Open decisions

Decided: the direction (D36), Founders (section 5), the faster schedule
(section 6), and the free/full line (section 3).

1. **How the unlock works:** A (one app, unlocked), B or C (section 2).
2. **The free/full line: decided** 2026-12-06 (section 3), with some new
   Shop items full-only (3.6). Still open: whether Supporter Pack items show
   locked (3.4).
3. **Steamworks** (GodotSteam) for Steam DLC: a new dependency.
4. **Updater changes** for the Steam build: a discuss-first area.
5. **New species for launch:** two, each with Rare and Epic versions, plus
   the full-edition wardrobe. Which two?
6. **Measuring use**, if anything is to be added (section 6).

**Answered 2026-12-13** (`docs/split-build-plan.md`, section 6): unlock
**A**; the Founder mark in its own file `edition.json`; the lock on picture
30 as drawn; Supporter Pack items stay hidden until owned; the two species
are settled in design sessions, one at a time; GodotSteam and the Steam
updater are decided in February; every full player gets creator mode; no
measuring.
