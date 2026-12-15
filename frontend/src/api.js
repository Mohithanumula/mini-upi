// Where each backend service lives
const BANKS = {
  bankA: "http://localhost:8000",
  bankB: "http://localhost:8002",
};
const SWITCH_URL = "http://localhost:8001";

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
