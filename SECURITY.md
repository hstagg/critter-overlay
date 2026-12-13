# Security

Critter Overlay runs on your desktop and installs its own updates, so
security reports are taken seriously.

## Reporting a problem

Please report it privately, not in a public issue:

1. Go to the repository's **Security** tab.
2. Choose **Report a vulnerability**.

That opens a private report only the maintainer can read. Say what you
found, which version (it is under the app's name in its window) and how to reproduce it.

## What is in scope

- The app (`godot/`), its Windows helper (`native/`) and the installer
  (`installer/`).
- The update path: the app asks GitHub for the newest release, downloads the
  installer and checks it against the SHA-256 GitHub publishes before running
  it (`godot/updater.gd`).
- Files the app opens from other people: shared critters (`.critter` files
  and codes) and imported pictures.

## Supported versions

Only the newest release gets fixes. Installed copies update themselves, so
the fix reaches players as a new release.

## Good to know

- The installer is not code-signed yet. Download it only from this
  repository's releases or the itch.io page, and compare its SHA-256 with the
  one shown on the release page if in doubt.
- The app has no accounts and sends nothing about you: see the Privacy
  section of the README.
