import { useEffect, useState } from "react";
import { getAccount, getTransactions, sendPayment } from "./api";
import HelpChat from "./HelpChat";
import PayByText from "./PayByText";

const USERS = ["mohith@bankA", "anumula@bankB"];

function formatEuro(cents) {
  return `€${(cents / 100).toFixed(2)}`;
}

// 🆕 "2026-12-15T23:44:12Z" -> "15 Dec, 23:44"
function formatTime(iso) {
  return new Date(iso).toLocaleString("en-IE", {
    day: "numeric", month: "short", hour: "2-digit", minute: "2-digit",
  });
}

export default function App() {
  const [vpa, setVpa] = useState(USERS[0]);
  const [account, setAccount] = useState(null);
  const [txns, setTxns] = useState([]); // 🆕 transaction history
  const [error, setError] = useState("");

  const [payee, setPayee] = useState(USERS[1]);
  const [amount, setAmount] = useState("");
  const [message, setMessage] = useState(null);
  const [sending, setSending] = useState(false);
  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    getAccount(vpa)
      .then((acc) => {
        setAccount(acc);
        setError("");
      })
      .catch((e) => {
        setAccount(null);
        setError(e.message);
      });
    // 🆕 also load the history
    getTransactions(vpa)
      .then(setTxns)
      .catch(() => setTxns([]));
  }, [vpa, refresh]);

  async function handleSend(e) {
    e.preventDefault();
    setMessage(null);
    const cents = Math.round(parseFloat(amount) * 100);
    if (!cents || cents <= 0) {
      setMessage({ ok: false, text: "Enter an amount above €0" });
      return;
    }
    setSending(true);
    try {
      await sendPayment(vpa, payee, cents);
      setMessage({ ok: true, text: `Sent ${formatEuro(cents)} to ${payee} ✅` });
      setAmount("");
      setRefresh((r) => r + 1);
    } catch (err) {
      setMessage({ ok: false, text: err.message });
      setRefresh((r) => r + 1); // a failed payment may have been reversed, so reload
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-100 flex justify-center p-6">
      <div className="w-full max-w-sm space-y-5">
        <header className="flex items-center justify-between">
          <h1 className="text-xl font-bold text-slate-800">Mini-UPI 💸</h1>
          <select
            value={vpa}
            onChange={(e) => {
              setVpa(e.target.value);
              setMessage(null);
            }}
            className="rounded-lg border border-slate-300 bg-white px-2 py-1 text-sm"
          >
            {USERS.map((u) => (
              <option key={u} value={u}>{u}</option>
            ))}
          </select>
        </header>

        {error && (
          <p className="rounded-lg bg-red-100 p-3 text-sm text-red-700">{error}</p>
        )}

        {account && (
          <div className="rounded-2xl bg-linear-to-br from-indigo-600 to-violet-600 p-6 text-white shadow-lg">
            <p className="text-sm opacity-80">Hi, {account.holder_name} 👋</p>
            <p className="mt-4 text-xs uppercase tracking-wide opacity-70">Balance</p>
            <p className="text-4xl font-bold">{formatEuro(account.balance_cents)}</p>
            <p className="mt-4 text-xs opacity-70">{account.vpa}</p>
          </div>
        )}

        <form onSubmit={handleSend} className="rounded-2xl bg-white p-5 shadow space-y-3">
          <h2 className="font-semibold text-slate-800">Send money</h2>
          <label className="block text-sm text-slate-600">
            To
            <input
              value={payee}
              onChange={(e) => setPayee(e.target.value)}
              placeholder="name@bankB"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
            />
          </label>
          <label className="block text-sm text-slate-600">
            Amount (€)
            <input
              value={amount}
              onChange={(e) => setAmount(e.target.value)}
              type="number"
              step="0.01"
              min="0"
              placeholder="0.00"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
            />
          </label>
          <button
            type="submit"
            disabled={sending}
            className="w-full rounded-lg bg-indigo-600 py-2 font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            {sending ? "Sending…" : "Send 💸"}
          </button>
          {message && (
            <p className={`rounded-lg p-3 text-sm ${message.ok ? "bg-green-100 text-green-700" : "bg-red-100 text-red-700"}`}>
              {message.text}
            </p>
          )}
        </form>
        <PayByText payerVpa={vpa} onSent={() => setRefresh((r) => r + 1)} />

        {/* 🆕 Recent activity */}
        <section className="rounded-2xl bg-white p-5 shadow">
          <h2 className="mb-3 font-semibold text-slate-800">Recent activity</h2>
          {txns.length === 0 && <p className="text-sm text-slate-500">No transactions yet</p>}
          <ul className="divide-y divide-slate-100">
            {txns.map((t) => {
              const sent = t.payer_vpa === vpa;
              const other = sent ? t.payee_vpa : t.payer_vpa;
              const isRefund = t.reference?.endsWith("-refund");
              return (
                <li key={t.id} className="flex items-center justify-between py-3">
                  <div>
                    <p className="text-sm font-medium text-slate-800">
                      {isRefund ? "↩️ Refund" : sent ? "↑ To" : "↓ From"} {other}
                    </p>
                    <p className="text-xs text-slate-500">{formatTime(t.created_at)}</p>
                  </div>
                  <p className={`font-semibold ${sent ? "text-slate-800" : "text-green-600"}`}>
                    {sent ? "−" : "+"}{formatEuro(t.amount_cents)}
                  </p>
                </li>
              );
            })}
          </ul>
        </section>
        <HelpChat />
      </div>
    </div>
  );
}
