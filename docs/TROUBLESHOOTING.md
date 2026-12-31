# Troubleshooting

## "Windows protected your PC" when installing

The installer isn't signed yet, so SmartScreen doesn't know it. Choose
**More info**, then **Run anyway**. Some antivirus tools are wary of new,
unsigned apps that watch for idle time and register a global shortcut. Each
release page shows the installer's SHA-256, to check your download against.

## No critters appear

- **Paused?** Look at the tray icon by the clock: if it says paused, press
  **Ctrl+Shift+P** (or your own pause shortcut) or click the icon and choose
  Resume critters.
- **A full-screen app?** Critters hide while a game, film or presentation has
  the screen, and come back when it closes. (Settings › Desk › Pause in
  full-screen apps.)
- **Just started?** A couple arrive at once, then one more every few minutes
  of focus time, up to your limit (Settings › Desk).
- **Is it running?** Look for the little kitten face in the tray (it may be
  behind the ^ arrow). If not, start Critter Overlay from the Start menu.

## The pause shortcut does nothing

Another app may already use the same keys. Settings › App › Shortcuts:
pick another combination. If the App tab says the Windows helper isn't
loaded, the shortcut, start with Windows and full-screen pause are off:
reinstall to put the helper back.

## Critters are in the wrong place after changing displays

They redraw themselves inside their screen a couple of seconds after a
resolution, scaling or taskbar change. Critters live on one screen: the main
one, or with two or more screens the one picked in Settings › World ›
**Screen**. Critters thrown or dragged towards another screen come back. If
the picked screen is unplugged they move to the main screen until it is back.

## Settings or progress didn't save

Critter Overlay saves as you go and when it quits. If a save file is ever
damaged, it is set aside as `economy.json.corrupt-<time>` (or
`settings.json.corrupt-<time>`) and the last good copy is used. They're all in
`%APPDATA%\Critter Overlay`.

## Starting again

Settings › App › **Start over** clears your Collection, berries and
settings, and shows the welcome again. Your old save is kept beside the new one
as `economy.json.before-start-over`.

## Reporting a bug

Settings › App › Help:

- **Report a problem** sends the developer what you type, with your version,
  screens, settings and the recent log. **See what is sent** shows all of it
  first, and your Windows user name is taken out.
- **Copy diagnostics** puts the same on the clipboard instead: paste it into
  your message.
- **Open folder** shows the log files (`logs\godot.log` is the newest), if
  you're asked for them.

If the app closed by itself, its next start offers to send a crash report.
Nothing is sent anywhere unless you press Send or send it yourself. A
screenshot helps too (check it shows nothing private first).

## Uninstalling

Settings › Apps › Installed apps › Critter Overlay › Uninstall. Choose
**No** when it asks about deleting your data to keep it for a reinstall, or
**Yes** to delete it. Yes also removes v2.0's folder, including any custom
critters made in v2.0. The full edition and any codes are kept either way: they
are the files `edition.json` and `codes.json` in `%APPDATA%\Critter Overlay`.

If you have also played Critter Overlay from Steam on that PC, it uses the same
data, so uninstalling the itch.io copy doesn't ask: everything stays. To delete
it all the same, delete that folder yourself.
