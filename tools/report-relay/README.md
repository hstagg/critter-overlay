# The report relay

When a player presses **Send** on a crash report or on **Report a problem**,
Critter Overlay POSTs the report to this small Cloudflare Worker, which files
it as an issue in a private GitHub repository (`REPO` in `wrangler.toml`).
The app holds no key; the GitHub token lives here, as a Worker secret.

- Nothing is stored in the Worker and report bodies are not logged.
- The sender's address is used for the rate limit only (6 a minute) and is
  not filed with the report.
- A report is at most 100 KB: kind (`crash`, `manual` or `test`), the app's
  version, the player's note, the log's START line, the settings and the end
  of a log. `godot/report.gd` builds it and takes the Windows user name out.

## Test

```
node tools/report-relay/test.mjs
```

## Deploy

One time, by the repository's owner:

1. A free Cloudflare account, then `npx wrangler login` in this folder.
2. A fine-grained GitHub token that can do one thing: **Issues: read and
   write** on the private reports repository, and nothing else. Give it to the
   Worker, not to anyone or anything else:
   `npx wrangler secret put GITHUB_TOKEN`
3. `npx wrangler deploy`. It prints the Worker's address.
4. Put that address, with `/report` on the end, in `URL` in `godot/report.gd`.
   With `URL` empty no build offers reports.

Deployed on 2026-12-06 as `critter-reports.critteroverlay.workers.dev`.

To check it end to end: the Admin page's **Send a test report** files one
marked `test`.

## Turning it off

Delete the Worker (or revoke the token) and reports stop arriving; the app
then says a report could not be sent and offers to copy it instead.
