import { useState } from "react";
import { parsePayment, sendPayment } from "./api";

function formatEuro(cents) {
    return new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR" }).format(
        cents / 100,
    );
}

export default function PayByText({ payerVpa, onSent }) {
    const [text, setText] = useState("");
    const [intent, setIntent] = useState(null);
    const [error, setError] = useState("");
    const [message, setMessage] = useState("");
    const [busy, setBusy] = useState(false);

    async function handlePreview(e) {
        e.preventDefault();
        setBusy(true);
        setError("");
        setMessage("");
        setIntent(null);
        try {
            setIntent(await parsePayment(text));
        } catch (err) {
            setError(err.message);
        } finally {
            setBusy(false);
        }
    }

    async function handleConfirm() {
        setBusy(true);
        setError("");
        try {
            await sendPayment(payerVpa, intent.payee_vpa, intent.amount_cents);
            setMessage("Payment sent ✅");
            setIntent(null);
            setText("");
            onSent();
        } catch (err) {
            setError(err.message);
        } finally {
            setBusy(false);
        }
    }

    return (
        <div className="rounded-2xl bg-white p-5 shadow-sm">
            <h2 className="mb-3 font-semibold text-slate-800">Pay by typing</h2>
            <form onSubmit={handlePreview} className="flex gap-2">
                <input
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    placeholder="e.g. send five euros to anumula at bankB"
                    className="flex-1 rounded-lg border border-slate-300 px-3 py-2"
                />
                <button
                    type="submit"
                    disabled={busy || text.trim().length < 3}
                    className="rounded-lg bg-indigo-600 px-4 py-2 text-white disabled:opacity-50"
                >
                    Preview
                </button>
            </form>

            {intent && (
                <div className="mt-4 rounded-lg bg-indigo-50 p-4">
                    <p className="text-slate-800">
                        Send <strong>{formatEuro(intent.amount_cents)}</strong> to{" "}
                        <strong>{intent.payee_vpa}</strong>?
                    </p>
                    <div className="mt-3 flex gap-2">
                        <button
                            onClick={handleConfirm}
                            disabled={busy}
                            className="rounded-lg bg-indigo-600 px-4 py-2 text-white disabled:opacity-50"
                        >
                            Confirm
                        </button>
                        <button
                            onClick={() => setIntent(null)}
                            disabled={busy}
                            className="rounded-lg border border-slate-300 px-4 py-2"
                        >
                            Cancel
                        </button>
                    </div>
                </div>
            )}

            {error && <p className="mt-3 text-red-600">{error}</p>}
            {message && <p className="mt-3 text-green-700">{message}</p>}
        </div>
    );
}