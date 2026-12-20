// Each backend is reached through Vite's proxy, so the same address works on any device
const BANKS = {
  bankA: "/bank-a",
  bankB: "/bank-b",
};
const SWITCH_URL = "/switch";
const AI_URL = "/ai";

// "mohith@bankA" -> Bank A's address
function bankUrl(vpa) {
  const code = vpa.split("@")[1];
  return BANKS[code];
}

// Get one account (name + balance) from its bank
export async function getAccount(vpa) {
  const res = await fetch(`${bankUrl(vpa)}/accounts/${vpa}`);
  if (!res.ok) throw new Error("Account not found");
  return res.json();
}

// Get the account's transaction history from its bank
export async function getTransactions(vpa) {
  const res = await fetch(`${bankUrl(vpa)}/accounts/${vpa}/transactions`);
  if (!res.ok) throw new Error("Could not load history");
  return res.json();
}

// Send a payment through the switch
export async function sendPayment(payerVpa, payeeVpa, amountCents) {
  const res = await fetch(`${SWITCH_URL}/payments`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Idempotency-Key": crypto.randomUUID(),
    },
    body: JSON.stringify({
      payer_vpa: payerVpa,
      payee_vpa: payeeVpa,
      amount_cents: amountCents,
    }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Invalid payment details");
  }
  return data;
}

// Ask the AI help centre a question
export async function askHelp(question) {
  const res = await fetch(`${AI_URL}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Please ask a longer question");
  }
  return data; // { answer, sources }
}

// Turn a sentence into a payment preview
export async function parsePayment(text) {
  const res = await fetch(`${AI_URL}/assistant/parse`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: text }),
  });
  if (!res.ok) {
    throw new Error("Could not understand that payment");
  }
  return res.json();
}