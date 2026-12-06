// node tools/report-relay/test.mjs : the relay against a stand-in for GitHub.
import worker, { issueFor } from "./src/index.js";
import assert from "node:assert/strict";

const calls = [];
globalThis.fetch = async (url, init) => {
  calls.push({ url, init });
  return new Response("{}", { status: 201 });
};
const env = { REPO: "someone/inbox", GITHUB_TOKEN: "t0ken" };
const post = (body, headers = { "X-Critter-Report": "1" }, path = "/report", method = "POST") =>
  worker.fetch(new Request("https://relay.example" + path, { method, headers, body: method === "POST" ? body : undefined }), env);

const good = { kind: "crash", version: "3.4.0", when: "2026-12-06T18:00:00Z", note: "", system: "START", settings: "{}",
  log: ["line", "PAIR start sniff hedgehog to kitten", "", ""].join(String.fromCharCode(10)) };

let r = await post(JSON.stringify(good));
assert.equal(r.status, 200);
assert.deepEqual(await r.json(), { ok: true });
assert.equal(calls.length, 1);
assert.equal(calls[0].url, "https://api.github.com/repos/someone/inbox/issues");
assert.equal(calls[0].init.headers.Authorization, "Bearer t0ken");
const issue = JSON.parse(calls[0].init.body);
assert.equal(issue.title, "[crash] 3.4.0: PAIR start sniff hedgehog to kitten");
assert.deepEqual(issue.labels, ["crash"]);
assert.ok(!issueFor({ ...good, note: "a ``` b" }).body.includes("a ``` b"), "a report cannot close its own code block");

assert.equal(issueFor({ ...good, kind: "manual", note: "The Shop went blank.\nMore." }).title, "[manual] 3.4.0: The Shop went blank.");
assert.equal((await post(JSON.stringify(good), {})).status, 400, "no header");
assert.equal((await post("not json")).status, 400);
assert.equal((await post(JSON.stringify({ ...good, kind: "spam" }))).status, 400);
assert.equal((await post("x".repeat(100001))).status, 413);
assert.equal((await post("", {}, "/", "GET")).status, 404);
assert.equal(calls.length, 1, "nothing else reached the inbox");

env.LIMITER = { limit: async () => ({ success: false }) };
assert.equal((await post(JSON.stringify(good))).status, 429);
delete env.LIMITER;
globalThis.fetch = async () => new Response("no", { status: 401 });
assert.equal((await post(JSON.stringify(good))).status, 502);
console.log("relay test: PASS");
