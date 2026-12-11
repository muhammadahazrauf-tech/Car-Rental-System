import { useEffect, useState } from "react";
import api, { errMsg, money } from "../api";

const today = () => new Date().toISOString().slice(0, 10);

export default function BookingModal({ car, onClose, onDone }) {
  const [start, setStart] = useState(today());
  const [end, setEnd] = useState(today());
  const [taken, setTaken] = useState([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.get(`/cars/${car._id}/booked-dates`).then((r) => setTaken(r.data)).catch(() => {});
  }, [car._id]);

  const days = Math.max(0, Math.round((new Date(end) - new Date(start)) / 86400000) + 1);
  const total = days * car.price_per_day;

  const submit = async () => {
    setError("");
    setBusy(true);
    try {
      await api.post("/bookings", { car_id: car._id, start_date: start, end_date: end });
      onDone(`${car.brand} ${car.name} booked successfully`);
    } catch (e) {
      setError(errMsg(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h2>Book {car.brand} {car.name}</h2>
        <div className="grid2">
          <label>Pick-up date
            <input type="date" min={today()} value={start}
              onChange={(e) => { setStart(e.target.value); if (e.target.value > end) setEnd(e.target.value); }} />
          </label>
          <label>Return date
            <input type="date" min={start} value={end} onChange={(e) => setEnd(e.target.value)} />
          </label>
        </div>

        {taken.length > 0 && (
          <div className="notice">
            <strong>Already booked:</strong>
            {taken.map((t, i) => <div key={i}>{t.start_date} to {t.end_date}</div>)}
          </div>
        )}

        <div className="summary">
          <span>{days} day(s) × {money(car.price_per_day)}</span>
          <strong>{money(total)}</strong>
        </div>
        {error && <p className="error">{error}</p>}

        <div className="row end">
          <button className="btn ghost" onClick={onClose}>Cancel</button>
          <button className="btn" disabled={busy || days < 1} onClick={submit}>
            {busy ? "Booking..." : "Confirm booking"}
          </button>
        </div>
      </div>
    </div>
  );
}
