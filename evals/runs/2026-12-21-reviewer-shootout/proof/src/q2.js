const { createHmac, timingSafeEqual } = require("node:crypto");

// Splits a repair bill in integer cents. Shares add up to the total exactly, and the
// first members in the list pay the leftover cents.
function splitCost(totalCents, memberIds) {
  if (!Number.isInteger(totalCents) || totalCents < 0) throw new RangeError("bad total");
  if (memberIds.length === 0) throw new RangeError("no members");
  const base = Math.floor(totalCents / memberIds.length);
  let extra = totalCents - base * memberIds.length;
  return memberIds.map((id) => ({ id, cents: base + (extra-- > 0 ? 1 : 0) }));
}

// Newest first. Does not change the array it is given. `at` is always a number (ms).
function latest(entries, limit = 10) {
  return [...entries].sort((a, b) => b.at - a.at).slice(0, limit);
}

// null and undefined both mean "no nickname". An empty nickname is allowed and is shown as is.
function displayName(member) {
  return member.nickname == null ? member.name : member.nickname;
}

// Calls fn up to 3 times. Only "aborted" errors are retried; the last error is rethrown.
async function withRetry(fn) {
  for (let attempt = 1; ; attempt += 1) {
    try {
      return await fn();
    } catch (err) {
      if (err?.code !== "aborted" || attempt === 3) throw err;
      await new Promise((resolve) => setTimeout(resolve, 50 * 2 ** attempt));
    }
  }
}

// Checks a webhook's hex HMAC-SHA256 signature against the raw request body.
function validSignature(rawBody, hexSignature, secret) {
  const expected = createHmac("sha256", secret).update(rawBody).digest();
  const given = Buffer.from(String(hexSignature), "hex");
  return given.length === expected.length && timingSafeEqual(given, expected);
}

module.exports = { splitCost, latest, displayName, withRetry, validSignature };
