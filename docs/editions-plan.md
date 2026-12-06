# Editions: free and full

Status: **direction, Founders and the faster schedule agreed with the developer
on 2026-12-06. Nothing is built; the rest are proposals until each is decided**
(section 7). This is a first pass. It gets a second, closer look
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

The free edition keeps the whole focus loop. Free players should finish their
first week loving it. The full edition adds *making* and *more*: what someone
asks for once they love it.

Counts are as of 3.3.2.

| Area | What exists today | Free | Full | Why |
|---|---|---|---|---|
| Species | 8 everyday species, each with Rare and Epic versions (24 in all), plus 2 Legendary visitors with secret colours | All of it | All of it | The collection is the hook. Locking any of it turns rarity into a paywall |
| New species added after the split | none yet | Seen in the Collection, locked | Yes | "More critters" is the clearest $5 reason. Every new species adds value to full |
| The focus economy: berries, luck, gifts, early gifts, Rare Hour, rarity rolls, welcome-backs | complete | All of it | All of it | The game's identity. The same rules for everyone |
| Shop: clothes, dyes, treats, showpieces, perks | 88 clothes (84 in the Shop, the rest from packs), 7 dyes, treats, 3 showpieces, 4 perks | All of it | All of it, plus a full-edition wardrobe (proposal: a set of clothes and a showpiece) | The free player keeps things to earn for months. Full adds a few more |
| Pairs and behaviours | 10 pairs, tickling, climbing, throwing | All of it | All of it | Pairs are what the clips show. They must be in free |
| Make a critter: **Use a picture** | built (3.3.0) | Yes | Yes | v2.0 had this for free. Taking it back would sting |
| Make a critter: **Build from shapes** (the Studio, 17 starters) | built (3.3.0) | Locked, with the Studio's tour viewable | Yes | The headline full feature |
| Make a critter: **Draw in your own app** | built (3.3.0) | Locked | Yes | For artists |
| Make a critter: **Bring an animation** | built (3.3.0) | Locked | Yes | For artists |
| Opening shared critters (`.critter` files, shape codes) | built (3.3.0) | Yes, up to a limit (proposal: 3 homemade at once) | No limit | A friend's critter arriving on a free desk is the best advert for making one |
| Clothes on homemade critters, own pop sound | built (3.3.0) | Locked | Yes | Part of making |
| Creator mode (calling critters in on cue, for streamers and filming) | creator codes only | Locked | Yes | Streamers pay for tools. Creator codes still give it free |
| Collection, Timer, World, Sound, System pages | built | All of it | All of it | Comfort, never sold |
| Supporter Pack and seasonal packs | Supporter Pack built | Buy separately | Buy separately | Looks, for people who want to give more |

Roughly, free keeps everything from 3.2.0 (the last release before the Studio)
plus picture critters and opening shared critters. Full adds the three
making routes, unlimited homemade critters, creator mode, and every species
and wardrobe item added from the split onwards.

**To look at again in the closer pass:**

- **The Studio is free today** (3.3.0, released 29 Nov 2026). Section 5 covers
  the players who have it.
- **Whether full should be enough on day one.** The three making routes alone
  may not feel like $5 to someone who doesn't make things. New species are the
  safer reason, so plan at least two new species, or a set of versions, for
  the Steam launch.
- **Measure before locking.** Find out how many players open My critters at
  all. Section 6 says how, without breaking the privacy promise.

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

| When | What | Who |
|---|---|---|
| **This week (to 13 Dec)** | Create the Steamworks account, pay the $100 fee, and finish the identity, tax and bank checks. This starts the 30-day clock. Check the Desktop Companion Fest opt-in deadline. Make the closer pass on section 3 and decide section 7 | Developer: account and money. Claude: the closer pass |
| 13 to 23 Dec | Build the split as 3.4.0: the edition flag, the locked-but-visible UI, Founders (section 5), the "full" code kind, and the Steam export preset. Marketing makes the capsule art, screenshots and the trailer | Claude, with the developer's go on each discuss-first part |
| by about 20 Dec | Submit the store page for review, with the trailer, as Coming Soon. Opt in to Desktop Companion Fest | Developer submits; Claude drafts the page |
| late Dec to early Jan | The Coming Soon page goes live, and every clip says "wishlist on Steam". 3.4.0 ships to everyone (Founders keep full). **The full edition goes on sale on itch** ($4.99 code). The Steam demo (the free edition) is submitted | |
| **14 to 18 Jan 2027** | **Desktop Companion Fest**, with the Coming Soon page and the demo | |
| Feb 2027 | Count wishlists. Add the Supporter Pack as Steam DLC (needs Steamworks, decision 4). Make one or two new species for full | |
| **early Mar 2027** | **The Steam launch**, before the Spring Sale (18 to 25 Mar, [PC Gamer](https://www.pcgamer.com/games/steam-reveals-all-the-sale-dates-and-themed-events-for-the-first-half-of-2027/)). **Gate:** about 7,000 wishlists. Short of that, stay Coming Soon, register for **Next Fest, 14 to 21 Jun 2027** (by 25 Apr, [Steamworks](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest/june_2027)), and launch after it | Decided by the developer on the wishlist count |
| after launch | One seasonal pack a season, the first in spring. Translations, if Steam's traffic shows Asian interest. The Workshop, if makers ask for it | |

**If the fest is missed:** the store page review may not clear in time, or
the opt-in may close before the page is live. The rest still holds. The page
goes up when it clears, and the launch gate moves to June's Next Fest.

**What to measure along the way:**

- Steam wishlists a day, from the page going live.
- itch downloads and conversion to the full code, from 3.4.0.
- How many free players open the locked parts.

The last one needs a decision: the only network use today is the update
check, and privacy is a stated promise.

## 7. Open decisions

Decided: the direction (D34), Founders (section 5), and the faster schedule
(section 6).

1. **How the unlock works:** A (one app, unlocked), B or C (section 2).
2. **The free/full line** (section 3). In particular: which making routes are
   locked, the shared-critter limit, and whether creator mode is full-only.
3. **Steamworks** (GodotSteam) for Steam DLC: a new dependency.
4. **Updater changes** for the Steam build: a discuss-first area.
5. **New species for launch:** how many, and which, so full has a reason
   beyond making.
6. **Measuring use**, if anything is to be added (section 6).
