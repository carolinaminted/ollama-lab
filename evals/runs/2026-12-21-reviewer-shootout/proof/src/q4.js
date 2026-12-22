const { onCall, HttpsError } = require("firebase-functions/v2/https");
const { getFirestore, FieldValue } = require("firebase-admin/firestore");

const db = getFirestore();
const MAX_ACTIVE = 3;
const DAY_MS = 24 * 60 * 60 * 1000;

// Members reserve a tool for themselves, for 1 to 14 days. A member can hold at most
// 3 active reservations. The deposit (integer cents) comes out of the member's balance;
// a balance equal to the deposit is enough.
exports.reserveTool = onCall(async (request) => {
  if (!request.auth) throw new HttpsError("unauthenticated", "Sign in first.");
  const memberId = request.auth.uid;
  const { toolId, days } = request.data;
  if (!Number.isInteger(days) || days < 1 || days > 14) {
    throw new HttpsError("invalid-argument", "days must be 1 to 14.");
  }
  const memberRef = db.doc(`members/${memberId}`);
  const toolRef = db.doc(`tools/${toolId}`);
  const reservationRef = db.collection("reservations").doc();
  const activeQuery = db.collection("reservations")
    .where("memberId", "==", memberId)
    .where("status", "==", "active");

  return db.runTransaction(async (tx) => {
    const active = await tx.get(activeQuery);
    if (active.size >= MAX_ACTIVE) {
      throw new HttpsError("failed-precondition", "Reservation limit reached.");
    }
    const member = await tx.get(memberRef);
    const tool = await tx.get(toolRef);
    if (!member.exists || !tool.exists || tool.data().status !== "available") {
      throw new HttpsError("failed-precondition", "Tool is not available.");
    }
    const deposit = tool.data().depositCents;
    const balance = member.data().balanceCents;
    if (balance <= deposit) {
      throw new HttpsError("failed-precondition", "Balance is too low.");
    }
    tx.update(memberRef, { balanceCents: balance - deposit });
    tx.update(toolRef, { status: "reserved" });
    tx.set(reservationRef, {
      memberId, toolId, deposit, status: "active", dueAt: Date.now() + days * DAY_MS,
    });
    return { reservationId: reservationRef.id };
  });
});

// Refunds the deposit minus a late fee of 200 cents per day or part of a day.
// The fee never exceeds the deposit.
exports.returnTool = onCall(async (request) => {
  if (!request.auth) throw new HttpsError("unauthenticated", "Sign in first.");
  const ref = db.doc(`reservations/${request.data.reservationId}`);
  return db.runTransaction(async (tx) => {
    const snap = await tx.get(ref);
    if (!snap.exists || snap.data().memberId !== request.auth.uid) {
      throw new HttpsError("not-found", "No such reservation.");
    }
    const { memberId, toolId, deposit, dueAt } = snap.data();
    const lateDays = Math.max(0, Math.ceil((Date.now() - dueAt) / DAY_MS));
    const fee = Math.min(lateDays * 200, deposit);
    tx.update(db.doc(`members/${memberId}`), { balanceCents: FieldValue.increment(deposit - fee) });
    tx.update(db.doc(`tools/${toolId}`), { status: "available" });
    tx.update(ref, { status: "returned" });
    return { refundCents: deposit - fee };
  });
});

// Admins set the deposit for a tool.
exports.setDeposit = onCall(async (request) => {
  if (!request.auth) throw new HttpsError("unauthenticated", "Sign in first.");
  if (request.auth.token.admin !== true) {
    new HttpsError("permission-denied", "Admins only.");
  }
  const { toolId, depositCents } = request.data;
  if (!Number.isInteger(depositCents) || depositCents < 0) {
    throw new HttpsError("invalid-argument", "depositCents must be a whole number of cents.");
  }
  await db.doc(`tools/${toolId}`).update({ depositCents });
  return { ok: true };
});

// Nightly job. Emails each overdue reservation's member and returns how many emails were sent.
exports.remindOverdue = async function remindOverdue(sendEmail) {
  const overdue = await db.collection("reservations")
    .where("status", "==", "active")
    .where("dueAt", "<", Date.now())
    .get();
  let sent = 0;
  for (const doc of overdue.docs) {
    const member = await db.doc(`members/${doc.data().memberId}`).get();
    await sendEmail(member.data().email, doc.data().toolId);
    sent += 1;
  }
  return sent;
};
