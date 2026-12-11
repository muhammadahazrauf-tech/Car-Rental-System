import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import api, { errMsg, money } from "../api";
import BookingModal from "./BookingModal.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { useToast } from "../context/ToastContext.jsx";

const IDEAS = ["Family SUV under 25000", "Cheapest automatic car", "Van for 10 people", "Luxury car for a wedding"];
const HELLO = { role: "ai", text: "Hi! Tell me about your trip and I'll find a free car for you." };

export default function AiAssistant() {
  const [open, setOpen] = useState(false);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [msgs, setMsgs] = useState([HELLO]);
  const [selected, setSelected] = useState(null);
  const { user } = useAuth();
  const { push } = useToast();
  const nav = useNavigate();
  const end = useRef(null);

  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs, open]);

  const send = async (preset) => {
    const q = (preset ?? text).trim();
    if (!q || busy) return;
    setText("");
    setBusy(true);
    setMsgs((m) => [...m, { role: "user", text: q }]);
    try {
      const { data } = await api.post("/ai/chat", { message: q });
      setMsgs((m) => [...m, { role: "ai", text: data.reply, cars: data.cars, source: data.source }]);
    } catch (e) {
      setMsgs((m) => [...m, { role: "ai", text: errMsg(e), error: true }]);
    } finally {
      setBusy(false);
    }
  };

  const book = (car) => {
    if (!user) { setOpen(false); nav("/login"); return; }
    setSelected(car);
  };

  return (
    <>
      {!open && (
        <button className="ai-fab" onClick={() => setOpen(true)} aria-label="Open AI assistant">✦ Ask AI</button>
      )}

      {open && (
        <div className="ai-panel">
          <div className="ai-head">
            <strong>✦ AI car assistant</strong>
            <button className="ai-close" onClick={() => setOpen(false)} aria-label="Close">×</button>
          </div>

          <div className="ai-body">
            {msgs.map((m, i) => (
              <div key={i} className={`bubble ${m.role} ${m.error ? "err" : ""}`}>
                <p>{m.text}</p>
                {m.cars?.map((c) => (
                  <div className="mini-car" key={c._id}>
                    <div>
                      <strong>{c.brand} {c.name}</strong>
                      <span className="muted small">{c.type} · {c.seats} seats · {c.transmission}</span>
                      <span className="price">{money(c.price_per_day)} / day</span>
                    </div>
                    <button className="btn small" onClick={() => book(c)}>Book</button>
                  </div>
                ))}
                {m.source && <span className="src">{m.source === "gemini" ? "Gemini" : "basic search"}</span>}
              </div>
            ))}
            {busy && <div className="bubble ai"><p className="muted">Thinking...</p></div>}
            <div ref={end} />
          </div>

          {msgs.length === 1 && (
            <div className="chips">
              {IDEAS.map((idea) => <button key={idea} onClick={() => send(idea)}>{idea}</button>)}
            </div>
          )}

          <form className="ai-input" onSubmit={(e) => { e.preventDefault(); send(); }}>
            <input value={text} maxLength={400} placeholder={user ? "e.g. SUV for 6 people under 20000" : "Log in to chat"}
              onChange={(e) => setText(e.target.value)} />
            <button className="btn small" disabled={busy}>Send</button>
          </form>
        </div>
      )}

      {selected && (
        <BookingModal
          car={selected}
          onClose={() => setSelected(null)}
          onDone={(msg) => { setSelected(null); push(msg, "success"); }}
        />
      )}
    </>
  );
}
