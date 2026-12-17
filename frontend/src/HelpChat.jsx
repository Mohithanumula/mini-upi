import { useState } from "react";
import { askHelp } from "./api";

export default function HelpChat() {
  const [messages, setMessages] = useState([
    { role: "bot", text: "Hi! Ask me anything about payments, refunds or your account 👋" },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleAsk(e) {
    e.preventDefault();
    const question = input.trim();
    if (!question) return;
    setMessages((m) => [...m, { role: "user", text: question }]);
    setInput("");
    setLoading(true);
    try {
      const { answer, sources } = await askHelp(question);
      setMessages((m) => [...m, { role: "bot", text: answer, sources }]);
    } catch (err) {
      setMessages((m) => [...m, { role: "bot", text: `⚠️ ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="rounded-2xl bg-white p-5 shadow">
      <h2 className="mb-3 font-semibold text-slate-800">Help 💬</h2>

      <div className="max-h-80 space-y-3 overflow-y-auto">
        {messages.map((msg, i) => (
          <div key={i} className={msg.role === "user" ? "text-right" : "text-left"}>
            <p
              className={`inline-block max-w-[85%] rounded-2xl px-3 py-2 text-sm ${
                msg.role === "user" ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-800"
              }`}
            >
              {msg.text}
            </p>
            {msg.sources && (
              <p className="mt-1 text-xs text-slate-400">📄 {msg.sources.join(", ")}</p>
            )}
          </div>
        ))}
        {loading && <p className="text-sm text-slate-400">Thinking… 🤔</p>}
      </div>

      <form onSubmit={handleAsk} className="mt-3 flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="e.g. Why did my payment fail?"
          className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <button
          type="submit"
          disabled={loading}
          className="rounded-lg bg-indigo-600 px-4 text-sm font-semibold text-white disabled:opacity-50"
        >
          Ask
        </button>
      </form>
    </section>
  );
}
