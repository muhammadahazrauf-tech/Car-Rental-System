import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api, { errMsg } from "../api";
import CarCard from "../components/CarCard.jsx";
import BookingModal from "../components/BookingModal.jsx";
import Pager from "../components/Pager.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { useToast } from "../context/ToastContext.jsx";
import useLive from "../hooks/useLive.js";

const TYPES = ["Hatchback", "Sedan", "SUV", "Van", "Luxury"];

export default function Cars() {
  const [cars, setCars] = useState([]);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({ search: "", type: "", available: false });
  const [selected, setSelected] = useState(null);
  const { user } = useAuth();
  const { push } = useToast();
  const nav = useNavigate();

  const load = useCallback(async () => {
    try {
      const { data } = await api.get("/cars", {
        params: {
          page,
          limit: 12,
          search: filters.search || undefined,
          type: filters.type || undefined,
          available: filters.available || undefined,
        },
      });
      setCars(data.items);
      setPages(data.pages);
      setTotal(data.total);
      if (page > data.pages) setPage(data.pages);
    } catch (e) {
      push(errMsg(e), "error");
    } finally {
      setLoading(false);
    }
  }, [filters, page, push]);

  useEffect(() => {
    const t = setTimeout(load, 250);
    return () => clearTimeout(t);
  }, [load]);

  useLive("cars_changed", load); // refresh instantly when anyone books or the admin edits

  const book = (car) => (user ? setSelected(car) : nav("/login"));
  const set = (k) => (e) => {
    setPage(1);
    setFilters({ ...filters, [k]: e.target.type === "checkbox" ? e.target.checked : e.target.value });
  };

  return (
    <>
      <section className="hero">
        <h1>Find your ride, book in a minute</h1>
        <p>Availability updates live, so what you see is what's free right now.</p>
      </section>

      <div className="filters card">
        <input placeholder="Search by name or brand..." value={filters.search} onChange={set("search")} />
        <select value={filters.type} onChange={set("type")}>
          <option value="">All types</option>
          {TYPES.map((t) => <option key={t}>{t}</option>)}
        </select>
        <label className="check">
          <input type="checkbox" checked={filters.available} onChange={set("available")} />
          Only available today
        </label>
      </div>

      {loading ? (
        <p className="center muted">Loading cars...</p>
      ) : cars.length === 0 ? (
        <p className="center muted">No cars match your search.</p>
      ) : (
        <>
          <p className="muted small">{total} cars found</p>
          <div className="grid">
            {cars.map((c) => <CarCard key={c._id} car={c} onBook={book} />)}
          </div>
          <Pager page={page} pages={pages} onChange={setPage} />
        </>
      )}

      {selected && (
        <BookingModal
          car={selected}
          onClose={() => setSelected(null)}
          onDone={(msg) => { setSelected(null); push(msg, "success"); load(); }}
        />
      )}
    </>
  );
}
