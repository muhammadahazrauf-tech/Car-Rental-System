import { money } from "../api";

export default function CarCard({ car, onBook }) {
  const unavailable = !car.available;
  const status = unavailable ? "Unavailable" : car.booked_today ? "Booked today" : "Available";
  const cls = unavailable ? "bad" : car.booked_today ? "warn" : "good";

  return (
    <article className="card car">
      <div className="car-img">
        {car.image ? (
          <img src={car.image} alt={car.name} onError={(e) => (e.currentTarget.style.display = "none")} />
        ) : null}
        <span className="car-brand">{car.brand}</span>
        <span className={`pill ${cls}`}>{status}</span>
      </div>
      <div className="car-body">
        <h3>{car.brand} {car.name}</h3>
        <p className="muted small">{car.description}</p>
        <div className="tags">
          <span>{car.type}</span>
          <span>{car.seats} seats</span>
          <span>{car.transmission}</span>
          <span>{car.fuel}</span>
        </div>
        <div className="car-foot">
          <div><strong>{money(car.price_per_day)}</strong> <span className="muted small">/ day</span></div>
          <button className="btn" disabled={unavailable} onClick={() => onBook(car)}>Book now</button>
        </div>
      </div>
    </article>
  );
}
