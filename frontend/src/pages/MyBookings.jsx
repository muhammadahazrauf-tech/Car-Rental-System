import { useCallback, useEffect, useState } from "react";
import api, { errMsg, money } from "../api";
import { useToast } from "../context/ToastContext.jsx";
import useLive from "../hooks/useLive.js";

export default function MyBookings() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const { push } = useToast();

  const load = useCallback(async () => {
    try {
      setRows((await api.get("/bookings/my")).data);
    } catch (e) {
      push(errMsg(e), "error");
    } finally {
      setLoading(false);
    }
  }, [push]);

  useEffect(() => { load(); }, [load]);
  useLive("bookings_changed", load);

  const cancel = async (id) => {
    if (!window.confirm("Cancel this booking?")) return;
    try {
      await api.patch(`/bookings/${id}/cancel`);
      push("Booking cancelled", "success");
      load();
    } catch (e) {
      push(errMsg(e), "error");
    }
  };

  if (loading) return <p className="center muted">Loading...</p>;

  return (
    <>
      <h1>My bookings</h1>
      {rows.length === 0 ? (
        <p className="muted">You haven't booked anything yet.</p>
      ) : (
        <div className="list">
          {rows.map((b) => (
            <div className="card row between" key={b._id}>
              <div>
                <h3>{b.car_name}</h3>
                <p className="muted small">{b.start_date} to {b.end_date} · {b.days} day(s)</p>
              </div>
              <div className="row gap">
                <strong>{money(b.total_price)}</strong>
                <span className={`pill ${b.status === "confirmed" ? "good" : "bad"}`}>{b.status}</span>
                {b.status === "confirmed" && (
                  <button className="btn small danger" onClick={() => cancel(b._id)}>Cancel</button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </>
  );
}
