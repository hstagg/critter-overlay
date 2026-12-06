// The report relay. Critter Overlay POSTs a report here when a player presses
// Send (godot/report.gd); this files it as an issue in a private repository.
// The app holds no key: the GitHub token lives here, as a Worker secret.
//
// Nothing is stored here and report bodies are not logged. The sender's
// address is used for the rate limit only and is not filed with the report.

const MAX_BODY = 100000;
const KINDS = ["crash", "manual", "test"];
const SIGNS = ["Program crashed", "CrashHandlerException", "Dumping the backtrace"];

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json" } });

// Text for inside a code block: nothing in it can end the block.
const text = (value, most) => String(value ?? "").slice(0, most).replace(/```/g, "'''");

const block = (title, body, open = false) =>
  `<details${open ? " open" : ""}><summary>${title}</summary>\n\n\`\`\`text\n${body}\n\`\`\`\n\n</details>`;

export function issueFor(report) {
  const kind = report.kind;
  const version = text(report.version, 20).replace(/[^0-9A-Za-z. -]/g, "");
  const note = text(report.note, 2000).trim();
  const log = text(report.log, 30000);
  let about = note.split("\n")[0];
  if (kind === "crash") {
    const line = log.split("\n").find((l) => SIGNS.some((s) => l.includes(s)));
    about = about || (line || "crash").trim();
  }
  const title = `[${kind}] ${version}: ${about || "(no note)"}`.slice(0, 120);
  const body = [
    `**${kind}** report from Critter Overlay ${version}, ${text(report.when, 40)}`,
    block("Note", note || "(none)", true),
    block("Computer", text(report.system, 600), true),
    block("Settings", text(report.settings, 12000)),
    block("Log", log),
  ].join("\n\n");
  return { title, body, labels: [kind] };
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method !== "POST" || url.pathname !== "/report") {
      return json({ ok: false, error: "not found" }, 404);
    }
    if (request.headers.get("X-Critter-Report") !== "1") {
      return json({ ok: false, error: "not a report" }, 400);
    }
    const raw = await request.text();
    if (raw.length > MAX_BODY) {
      return json({ ok: false, error: "too big" }, 413);
    }
    let report;
    try {
      report = JSON.parse(raw);
    } catch {
      return json({ ok: false, error: "not JSON" }, 400);
    }
    if (typeof report !== "object" || report === null || !KINDS.includes(report.kind)) {
      return json({ ok: false, error: "not a report" }, 400);
    }
    if (env.LIMITER) {
      const { success } = await env.LIMITER.limit({ key: request.headers.get("CF-Connecting-IP") || "unknown" });
      if (!success) {
        return json({ ok: false, error: "too many reports, try again in a minute" }, 429);
      }
    }
    const filed = await fetch(`https://api.github.com/repos/${env.REPO}/issues`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${env.GITHUB_TOKEN}`,
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "critter-report-relay",
        "Content-Type": "application/json",
      },
      body: JSON.stringify(issueFor(report)),
    });
    if (!filed.ok) {
      console.log(`inbox refused a report: ${filed.status}`);
      return json({ ok: false, error: "the inbox did not take it" }, 502);
    }
    return json({ ok: true });
  },
};
