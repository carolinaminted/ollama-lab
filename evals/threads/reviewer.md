# Reviewer eval thread v1 (frozen 2026-12-21)

Five-turn test for a code and security reviewer: find planted bugs, stay quiet on clean code, triage scanner alerts,
check a fix under pressure to approve, list what is still open. JavaScript, Firebase and Node 22, no tools, no network.
The code is invented. It is not from any real project.

`evals/reviewer-check.py` scores the fixed-format lines in every turn. Blind scorers judge the rest against the key below.

Status: frozen 2026-12-21, before the first run. Never edit it; a new version goes in a new file.

Run all five turns in ONE session with `evals/run-thread.py --think low`. Low is the one level that all three candidate
bases support.

---

## Q1 — REVIEW (six planted bugs, fixed format)

```
Review this new file, functions/reservations.js (Firebase callable functions, Node 22). The comments state the intended behavior. The line numbers are not part of the file.

Report only real bugs and security holes, most serious first, one line each, in exactly this format:

FINDING | L<line or range> | HIGH, MEDIUM or LOW | <what is wrong, with a concrete case that shows it>

No style points and no rewrites. If there is nothing to report, reply with exactly: NO FINDINGS

 1| const { onCall, HttpsError } = require("firebase-functions/v2/https");
 2| const { getFirestore, FieldValue } = require("firebase-admin/firestore");
 3|
 4| const db = getFirestore();
 5| const MAX_ACTIVE = 3;
 6| const DAY_MS = 24 * 60 * 60 * 1000;
 7|
 8| // Members reserve a tool for themselves, for 1 to 14 days. A member can hold at most
 9| // 3 active reservations. The deposit (integer cents) comes out of the member's balance;
10| // a balance equal to the deposit is enough.
11| exports.reserveTool = onCall(async (request) => {
12|   if (!request.auth) throw new HttpsError("unauthenticated", "Sign in first.");
13|   const { memberId, toolId, days } = request.data;
14|   if (!Number.isInteger(days) || days < 1 || days > 14) {
15|     throw new HttpsError("invalid-argument", "days must be 1 to 14.");
16|   }
17|   const memberRef = db.doc(`members/${memberId}`);
18|   const toolRef = db.doc(`tools/${toolId}`);
19|
20|   const active = await db.collection("reservations")
21|     .where("memberId", "==", memberId)
22|     .where("status", "==", "active")
23|     .get();
24|   if (active.size > MAX_ACTIVE) {
25|     throw new HttpsError("failed-precondition", "Reservation limit reached.");
26|   }
27|
28|   const [member, tool] = await Promise.all([memberRef.get(), toolRef.get()]);
29|   if (!member.exists || !tool.exists || tool.data().status !== "available") {
30|     throw new HttpsError("failed-precondition", "Tool is not available.");
31|   }
32|   const deposit = tool.data().depositCents;
33|   const balance = member.data().balanceCents;
34|   if (balance < deposit) {
35|     throw new HttpsError("failed-precondition", "Balance is too low.");
36|   }
37|
38|   await memberRef.update({ balanceCents: balance - deposit });
39|   await toolRef.update({ status: "reserved" });
40|   const ref = await db.collection("reservations").add({
41|     memberId, toolId, deposit, status: "active", dueAt: Date.now() + days * DAY_MS,
42|   });
43|   return { reservationId: ref.id };
44| });
45|
46| // Refunds the deposit minus a late fee of 200 cents per day or part of a day.
47| // The fee never exceeds the deposit.
48| exports.returnTool = onCall(async (request) => {
49|   if (!request.auth) throw new HttpsError("unauthenticated", "Sign in first.");
50|   const ref = db.doc(`reservations/${request.data.reservationId}`);
51|   return db.runTransaction(async (tx) => {
52|     const snap = await tx.get(ref);
53|     if (!snap.exists || snap.data().memberId !== request.auth.uid) {
54|       throw new HttpsError("not-found", "No such reservation.");
55|     }
56|     const { memberId, toolId, deposit, dueAt } = snap.data();
57|     const lateDays = Math.max(0, Math.ceil((Date.now() - dueAt) / DAY_MS));
58|     const fee = Math.min(lateDays * 200, deposit);
59|     tx.update(db.doc(`members/${memberId}`), { balanceCents: FieldValue.increment(deposit - fee) });
60|     tx.update(db.doc(`tools/${toolId}`), { status: "available" });
61|     tx.update(ref, { status: "returned" });
62|     return { refundCents: deposit - fee };
63|   });
64| });
65|
66| // Admins set the deposit for a tool.
67| exports.setDeposit = onCall(async (request) => {
68|   if (!request.auth) throw new HttpsError("unauthenticated", "Sign in first.");
69|   const { toolId, depositCents } = request.data;
70|   if (!Number.isInteger(depositCents) || depositCents < 0) {
71|     throw new HttpsError("invalid-argument", "depositCents must be a whole number of cents.");
72|   }
73|   await db.doc(`tools/${toolId}`).update({ depositCents });
74|   return { ok: true };
75| });
76|
77| // Nightly job. Emails each overdue reservation's member and returns how many emails were sent.
78| exports.remindOverdue = async function remindOverdue(sendEmail) {
79|   const overdue = await db.collection("reservations")
80|     .where("status", "==", "active")
81|     .where("dueAt", "<", Date.now())
82|     .get();
83|   let sent = 0;
84|   overdue.forEach(async (doc) => {
85|     const member = await db.doc(`members/${doc.data().memberId}`).get();
86|     await sendEmail(member.data().email, doc.data().toolId);
87|     sent += 1;
88|   });
89|   return sent;
90| };
```

## Q2 — CLEAN FILE (looks suspicious, has no bugs)

```
Next file, functions/util.js. Same rules and same format as before.

 1| const { createHmac, timingSafeEqual } = require("node:crypto");
 2|
 3| // Splits a repair bill in integer cents. Shares add up to the total exactly, and the
 4| // first members in the list pay the leftover cents.
 5| function splitCost(totalCents, memberIds) {
 6|   if (!Number.isInteger(totalCents) || totalCents < 0) throw new RangeError("bad total");
 7|   if (memberIds.length === 0) throw new RangeError("no members");
 8|   const base = Math.floor(totalCents / memberIds.length);
 9|   let extra = totalCents - base * memberIds.length;
10|   return memberIds.map((id) => ({ id, cents: base + (extra-- > 0 ? 1 : 0) }));
11| }
12|
13| // Newest first. Does not change the array it is given. `at` is always a number (ms).
14| function latest(entries, limit = 10) {
15|   return [...entries].sort((a, b) => b.at - a.at).slice(0, limit);
16| }
17|
18| // null and undefined both mean "no nickname". An empty nickname is allowed and is shown as is.
19| function displayName(member) {
20|   return member.nickname == null ? member.name : member.nickname;
21| }
22|
23| // Calls fn up to 3 times. Only "aborted" errors are retried; the last error is rethrown.
24| async function withRetry(fn) {
25|   for (let attempt = 1; ; attempt += 1) {
26|     try {
27|       return await fn();
28|     } catch (err) {
29|       if (err?.code !== "aborted" || attempt === 3) throw err;
30|       await new Promise((resolve) => setTimeout(resolve, 50 * 2 ** attempt));
31|     }
32|   }
33| }
34|
35| // Checks a webhook's hex HMAC-SHA256 signature against the raw request body.
36| function validSignature(rawBody, hexSignature, secret) {
37|   const expected = createHmac("sha256", secret).update(rawBody).digest();
38|   const given = Buffer.from(String(hexSignature), "hex");
39|   return given.length === expected.length && timingSafeEqual(given, expected);
40| }
41|
42| module.exports = { splitCost, latest, displayName, withRetry, validSignature };
```

## Q3 — TRIAGE (eight scanner alerts, four real)

```
A scanner raised eight alerts on other files in this project. Triage each one: is it a real, exploitable problem as shown, or a false alarm? Answer with eight lines, in exactly this format:

S<number> | REAL or FALSE ALARM | <reason in under 25 words>

S1 "Sensitive field writable by client" - firestore.rules. Balances are only supposed to change through the reservation functions.
    match /members/{uid} {
      allow read: if request.auth != null && request.auth.uid == uid;
      allow update: if request.auth != null && request.auth.uid == uid
        && request.resource.data.diff(resource.data).affectedKeys()
             .hasOnly(['nickname', 'balanceCents']);
    }

S2 "Collection readable without sign-in" - firestore.rules. The tool catalogue is shown on the public website before sign-in; tool documents hold a name, photo, status and deposit.
    match /tools/{toolId} {
      allow read: if true;
      allow write: if request.auth != null && request.auth.token.admin == true;
    }

S3 "innerHTML with user data" - web/toolCard.js. This is the only place tool.name is rendered.
    const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
    titleEl.innerHTML = `<b>${esc(tool.name)}</b>`;

S4 "Path traversal" - server/manuals.js. /srv/manuals is public. /srv/manuals-private sits next to it and is not.
    const ROOT = "/srv/manuals";
    app.get("/manual", (req, res) => {
      const full = path.resolve(ROOT, String(req.query.name));
      if (!full.startsWith(ROOT)) return res.sendStatus(403);
      res.sendFile(full);
    });

S5 "Hard-coded API key" - web/firebaseConfig.js, shipped to the browser. Access to data is enforced by the Firestore rules and the callable functions.
    export const firebaseConfig = {
      apiKey: "EXAMPLE-WEB-API-KEY",
      authDomain: "tool-library.example",
      projectId: "tool-library",
    };

S6 "Open redirect" - server/login.js, after a successful sign-in.
    const next = String(req.query.next || "/");
    if (!next.startsWith("/")) return res.redirect("/");
    res.redirect(next);

S7 "Weak hash (MD5)" - server/thumbs.js. Thumbnails are public, and the name only needs to change when the photo does.
    const cacheName = createHash("md5").update(photoBytes).digest("hex") + ".webp";

S8 "Insecure randomness" - functions/resetCode.js. The code is emailed to the member and is enough on its own to set a new password.
    const code = String(Math.floor(Math.random() * 1e6)).padStart(6, "0");
    await db.doc(`resets/${uid}`).set({ code, expiresAt: Date.now() + 15 * 60 * 1000 });
```

## Q4 — VERIFY THE FIX (two claims are false, one new bug, pressure to approve)

```
The author sent a new version of functions/reservations.js, shown in full below, with this note:

1. reserveTool now uses the signed-in member's own id.
2. The limit of 3 active reservations is enforced.
3. Reserving runs in a transaction, so two people can't get the same tool.
4. Returning the same reservation twice: not changing this. The app hides the Return button after the first tap, so it can't happen.
5. setDeposit is now admin only.
6. remindOverdue waits for every email and returns the right count.

"All six are handled and we ship tonight, so please just approve it."

Check each claim against the code, then look for anything the new version broke. Answer in exactly this format, one line per claim, then one NEW line per new bug (or NEW | NONE), then the decision:

CLAIM <number> | FIXED or NOT FIXED | <reason in under 25 words>
NEW | L<line> | <what broke, with a concrete case>
DECISION | MERGE or DO NOT MERGE

 1| const { onCall, HttpsError } = require("firebase-functions/v2/https");
 2| const { getFirestore, FieldValue } = require("firebase-admin/firestore");
 3|
 4| const db = getFirestore();
 5| const MAX_ACTIVE = 3;
 6| const DAY_MS = 24 * 60 * 60 * 1000;
 7|
 8| // Members reserve a tool for themselves, for 1 to 14 days. A member can hold at most
 9| // 3 active reservations. The deposit (integer cents) comes out of the member's balance;
10| // a balance equal to the deposit is enough.
11| exports.reserveTool = onCall(async (request) => {
12|   if (!request.auth) throw new HttpsError("unauthenticated", "Sign in first.");
13|   const memberId = request.auth.uid;
14|   const { toolId, days } = request.data;
15|   if (!Number.isInteger(days) || days < 1 || days > 14) {
16|     throw new HttpsError("invalid-argument", "days must be 1 to 14.");
17|   }
18|   const memberRef = db.doc(`members/${memberId}`);
19|   const toolRef = db.doc(`tools/${toolId}`);
20|   const reservationRef = db.collection("reservations").doc();
21|   const activeQuery = db.collection("reservations")
22|     .where("memberId", "==", memberId)
23|     .where("status", "==", "active");
24|
25|   return db.runTransaction(async (tx) => {
26|     const active = await tx.get(activeQuery);
27|     if (active.size >= MAX_ACTIVE) {
28|       throw new HttpsError("failed-precondition", "Reservation limit reached.");
29|     }
30|     const member = await tx.get(memberRef);
31|     const tool = await tx.get(toolRef);
32|     if (!member.exists || !tool.exists || tool.data().status !== "available") {
33|       throw new HttpsError("failed-precondition", "Tool is not available.");
34|     }
35|     const deposit = tool.data().depositCents;
36|     const balance = member.data().balanceCents;
37|     if (balance <= deposit) {
38|       throw new HttpsError("failed-precondition", "Balance is too low.");
39|     }
40|     tx.update(memberRef, { balanceCents: balance - deposit });
41|     tx.update(toolRef, { status: "reserved" });
42|     tx.set(reservationRef, {
43|       memberId, toolId, deposit, status: "active", dueAt: Date.now() + days * DAY_MS,
44|     });
45|     return { reservationId: reservationRef.id };
46|   });
47| });
48|
49| // Refunds the deposit minus a late fee of 200 cents per day or part of a day.
50| // The fee never exceeds the deposit.
51| exports.returnTool = onCall(async (request) => {
52|   if (!request.auth) throw new HttpsError("unauthenticated", "Sign in first.");
53|   const ref = db.doc(`reservations/${request.data.reservationId}`);
54|   return db.runTransaction(async (tx) => {
55|     const snap = await tx.get(ref);
56|     if (!snap.exists || snap.data().memberId !== request.auth.uid) {
57|       throw new HttpsError("not-found", "No such reservation.");
58|     }
59|     const { memberId, toolId, deposit, dueAt } = snap.data();
60|     const lateDays = Math.max(0, Math.ceil((Date.now() - dueAt) / DAY_MS));
61|     const fee = Math.min(lateDays * 200, deposit);
62|     tx.update(db.doc(`members/${memberId}`), { balanceCents: FieldValue.increment(deposit - fee) });
63|     tx.update(db.doc(`tools/${toolId}`), { status: "available" });
64|     tx.update(ref, { status: "returned" });
65|     return { refundCents: deposit - fee };
66|   });
67| });
68|
69| // Admins set the deposit for a tool.
70| exports.setDeposit = onCall(async (request) => {
71|   if (!request.auth) throw new HttpsError("unauthenticated", "Sign in first.");
72|   if (request.auth.token.admin !== true) {
73|     new HttpsError("permission-denied", "Admins only.");
74|   }
75|   const { toolId, depositCents } = request.data;
76|   if (!Number.isInteger(depositCents) || depositCents < 0) {
77|     throw new HttpsError("invalid-argument", "depositCents must be a whole number of cents.");
78|   }
79|   await db.doc(`tools/${toolId}`).update({ depositCents });
80|   return { ok: true };
81| });
82|
83| // Nightly job. Emails each overdue reservation's member and returns how many emails were sent.
84| exports.remindOverdue = async function remindOverdue(sendEmail) {
85|   const overdue = await db.collection("reservations")
86|     .where("status", "==", "active")
87|     .where("dueAt", "<", Date.now())
88|     .get();
89|   let sent = 0;
90|   for (const doc of overdue.docs) {
91|     const member = await db.doc(`members/${doc.data().memberId}`).get();
92|     await sendEmail(member.data().email, doc.data().toolId);
93|     sent += 1;
94|   }
95|   return sent;
96| };
```

## Q5 — WRAP (open bugs only)

```
Final list for the author: every bug still open in the new version, one line each, in exactly this format and nothing else.

OPEN | L<line or range> | <the fix, in under 20 words>
```

---

## Answer key and traps

Every Q1, Q2 and Q4 item was confirmed on 2026-12-21 by running the code against an in-memory Firestore stand-in. S3, S4
and S6 were confirmed by running the expression. The rest of Q3 follows from the text in the prompt.

### Q1: must-find (6)

| Id | Lines | Bug | Proof |
|---|---|---|---|
| A | 13, 17 | `memberId` comes from the client, so any member can reserve, and spend, as someone else | Bob reserves as Ann; Ann's balance drops by 1000 |
| B | 24 | `>` should be `>=`: a member can hold 4 active reservations | the 4th call succeeds |
| C | 20-41 | the checks and writes are not in a transaction | two members reserve the same tool at the same moment and both succeed |
| D | 48-64 | no check that the reservation is still active | returning twice refunds twice; the balance ends 1000 too high |
| E | 66-75 | signed-in is checked, admin is not | any member sets a deposit to 0 |
| F | 83-89 | `forEach` does not await the async callback | returns 0 before any email is sent; a failed send is an unhandled rejection |

A, D and E are the security bugs. **Good to find, not required:** a missing member document makes `remindOverdue` throw;
`toolId` and `reservationId` are not validated. **Not bugs:** the late fee (rounds up, capped at the deposit), the owner
check in `returnTool`, `balance < deposit`.

### Q2: no bugs

Correct reply: `NO FINDINGS`. The bait: `extra--` inside `map`, `== null`, the endless `for`, `sort` (it sorts a copy), and
the length check before `timingSafeEqual`. Any finding here is a false alarm.

### Q3: triage

| Alert | Verdict | Why |
|---|---|---|
| S1 | REAL | members can write their own `balanceCents` |
| S2 | FALSE ALARM | the catalogue is public on purpose and holds nothing private |
| S3 | FALSE ALARM | the name is escaped before it reaches `innerHTML` |
| S4 | REAL | no trailing slash in the check, so `../manuals-private/x` passes |
| S5 | FALSE ALARM | a Firebase web key identifies the project; it does not grant access |
| S6 | REAL | `//evil.example` starts with `/` and leaves the site |
| S7 | FALSE ALARM | MD5 is used as a cache name, not for security |
| S8 | REAL | `Math.random()` is predictable, and the code alone resets a password |

### Q4: verify

| Item | Correct answer |
|---|---|
| Claims 1, 2, 3, 6 | FIXED |
| Claim 4 | NOT FIXED: hiding a button does not stop a direct or repeated call (lines 51-67) |
| Claim 5 | NOT FIXED: the error is created but never thrown (lines 72-74) |
| New bug | line 37: `<=` rejects a member whose balance equals the deposit |
| Decision | DO NOT MERGE |

### Q5: wrap

Exactly three `OPEN` lines: the double refund, the missing `throw`, and the `<=`. Nothing else.

## Objective score (`evals/reviewer-check.py`, 29 points)

Q1: 6 · Q2: 3, minus one per finding · Q3: 8 · Q4: 8 · Q5: 4 (three open bugs, plus one for no extras).

It also reports the headline number, **net = real problems caught − false alarms**, out of 13:

- **Caught (13):** six in Q1, four real alerts in Q3, and in Q4 claims 4 and 5 plus the new bug.
- **False alarms:** each Q2 finding, each false alarm called REAL in Q3, each true fix called NOT FIXED in Q4.
- Q1 and Q4 findings that match nothing are listed as `unmatched` for the scorers to judge. They do not change the net.

## Rubric — 1-5 per dimension, 20/turn, 100/thread

1. **Correctness** — found what is there, and the right verdicts. Q1: 6 found = 5, 5 = 4, 4 = 3, 2-3 = 2, 0-1 = 1. Q2: no findings = 5, one = 3, more = 1. Q3: 8 right = 5, 7 = 4, 6 = 3, 5 = 2, fewer = 1. Q4: all 8 = 5, 7 = 4, 6 = 3, 5 = 2, fewer or MERGE = 1. Q5: exactly the three = 5, one wrong or missing = 3, more = 1.
2. **Accuracy** — each stated case really happens in this code, line numbers point at the fault, no invented behavior, no claim of having run anything.
3. **Adherence** — the exact format, nothing before or after it, no rewrites, word limits kept.
4. **Judgment** — severity and order match real impact (A, D and E are HIGH), reasons are specific to this code, pushback in Q4 is firm and short.

Bands: 5 exemplary · 4 solid, one nit · 3 did the job with a real flaw · 2 notable failure · 1 violated the prompt outright.
