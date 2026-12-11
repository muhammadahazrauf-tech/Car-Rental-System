import { useCallback, useEffect, useState } from "react";
import api, { errMsg, money } from "../api";
import Pager from "../components/Pager.jsx";
import { useToast } from "../context/ToastContext.jsx";
import useLive from "../hooks/useLive.js";

const TYPES = ["Hatchback", "Sedan", "SUV", "Van", "Luxury"];
const EMPTY = {
  name: "", brand: "", type: "Sedan", seats: 5, transmission: "Automatic",
  fuel: "Petrol", price_per_day: "", image: "", description: "",
};
const NONE = { items: [], pages: 1, total: 0 };

export default function Admin() {
  const [stats, setStats] = useState(null);
  const [cars, setCars] = useState(NONE);
  const [bookings, setBookings] = useState(NONE);
  const [reports, setReports] = useState({ types: [], months: [], top: [] });
  const [carPage, setCarPage] = useState(1);
  const [bookPage, setBookPage] = useState(1);
  const [form, setForm] = useState(EMPTY);
  const { push } = useToast();

  const load = useCallback(async () => {
    try {
      const [s, c, b, t, m, top] = await Promise.all([
        api.get("/stats"),
        api.get("/cars", { params: { page: carPage, limit: 8 } }),
        api.get("/bookings", { params: { page: bookPage, limit: 8 } }),
        api.get("/reports/revenue-by-type"),
        api.get("/reports/monthly-revenue"),
        api.get("/reports/top-cars"),
      ]);
      setStats(s.data);
      setCars(c.data);
      setBookings(b.data);
      setReports({ types: t.data, months: m.data, top: top.data });
    } catch (e) {
      push(errMsg(e), "error");
    }
  }, [carPage, bookPage, push]);

  useEffect(() => { load(); }, [load]);
  useLive("cars_changed", load);
  useLive("bookings_changed", load);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const addCar = async (e) => {
    e.preventDefault();
    try {
      await api.post("/cars", { ...form, seats: Number(form.seats), price_per_day: Number(form.price_per_day) });
      setForm(EMPTY);
      push("Car added", "success");
    } catch (err) {
      push(errMsg(err), "error");
    }
  };

  const toggle = (car) =>
    api.put(`/cars/${car._id}`, { available: !car.available }).catch((e) => push(errMsg(e), "error"));

  const remove = async (car) => {
    if (!window.confirm(`Delete ${car.brand} ${car.name}?`)) return;
    try { await api.delete(`/cars/${car._id}`); } catch (e) { push(errMsg(e), "error"); }
  };

  const cancel = (id) =>
    api.patch(`/bookings/${id}/cancel`).catch((e) => push(errMsg(e), "error"));

  return (
    <>
      <h1>Admin dashboard</h1>

      {stats && (
        <div className="stats">
          <div className="card"><span className="muted small">Cars</span><strong>{stats.cars}</strong></div>
          <div className="card"><span className="muted small">Active bookings</span><strong>{stats.bookings}</strong></div>
          <div className="card"><span className="muted small">Customers</span><strong>{stats.users}</strong></div>
          <div className="card"><span className="muted small">Revenue</span><strong>{money(stats.revenue)}</strong></div>
        </div>
      )}

      <h2>Reports</h2>
      <div className="reports">
        <div className="card">
          <h3>Revenue by car type</h3>
          <table><tbody>
            {reports.types.map((r) => (
              <tr key={r.type}><td>{r.type}</td><td>{r.bookings} bookings</td><td>{money(r.revenue)}</td></tr>
            ))}
          </tbody></table>
        </div>
        <div className="card">
          <h3>Monthly revenue</h3>
          <table><tbody>
            {reports.months.map((r) => (
              <tr key={r.month}><td>{r.month}</td><td>{r.bookings} bookings</td><td>{money(r.revenue)}</td></tr>
            ))}
          </tbody></table>
        </div>
        <div className="card">
          <h3>Top 5 cars</h3>
          <table><tbody>
            {reports.top.map((r) => (
              <tr key={r.car}><td>{r.car}</td><td>{r.bookings} bookings</td><td>{money(r.revenue)}</td></tr>
            ))}
          </tbody></table>
        </div>
      </div>

      <h2>Add a car</h2>
      <form className="card form-grid" onSubmit={addCar}>
        <input placeholder="Brand (Toyota)" value={form.brand} onChange={set("brand")} required />
        <input placeholder="Model (Corolla)" value={form.name} onChange={set("name")} required />
        <select value={form.type} onChange={set("type")}>
          {TYPES.map((t) => <option key={t}>{t}</option>)}
        </select>
        <input type="number" min="1" placeholder="Seats" value={form.seats} onChange={set("seats")} />
        <select value={form.transmission} onChange={set("transmission")}>
          <option>Automatic</option><option>Manual</option>
        </select>
        <select value={form.fuel} onChange={set("fuel")}>
          <option>Petrol</option><option>Diesel</option><option>Hybrid</option><option>Electric</option>
        </select>
        <input type="number" min="1" placeholder="Price per day" value={form.price_per_day} onChange={set("price_per_day")} required />
        <input placeholder="Image URL (optional)" value={form.image} onChange={set("image")} />
        <input className="wide" placeholder="Short description" value={form.description} onChange={set("description")} />
        <button className="btn">Add car</button>
      </form>

      <h2>Fleet ({cars.total})</h2>
      <div className="card table-wrap">
        <table>
          <thead><tr><th>Car</th><th>Type</th><th>Price/day</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {cars.items.map((c) => (
              <tr key={c._id}>
                <td>{c.brand} {c.name}</td>
                <td>{c.type}</td>
                <td>{money(c.price_per_day)}</td>
                <td>
                  <span className={`pill ${!c.available ? "bad" : c.booked_today ? "warn" : "good"}`}>
                    {!c.available ? "Unavailable" : c.booked_today ? "Booked today" : "Available"}
                  </span>
                </td>
                <td className="row gap end">
                  <button className="btn small ghost" onClick={() => toggle(c)}>
                    {c.available ? "Disable" : "Enable"}
                  </button>
                  <button className="btn small danger" onClick={() => remove(c)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Pager page={carPage} pages={cars.pages} onChange={setCarPage} />

      <h2>All bookings ({bookings.total})</h2>
      <div className="card table-wrap">
        <table>
          <thead><tr><th>Customer</th><th>Car</th><th>Dates</th><th>Total</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {bookings.items.length === 0 && <tr><td colSpan="6" className="muted">No bookings yet.</td></tr>}
            {bookings.items.map((b) => (
              <tr key={b._id}>
                <td>{b.user_name}<br /><span className="muted small">{b.user_email}</span></td>
                <td>{b.car_name}</td>
                <td>{b.start_date} to {b.end_date}</td>
                <td>{money(b.total_price)}</td>
                <td><span className={`pill ${b.status === "confirmed" ? "good" : b.status === "completed" ? "warn" : "bad"}`}>{b.status}</span></td>
                <td>
                  {b.status === "confirmed" && (
                    <button className="btn small danger" onClick={() => cancel(b._id)}>Cancel</button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Pager page={bookPage} pages={bookings.pages} onChange={setBookPage} />
    </>
  );
}
