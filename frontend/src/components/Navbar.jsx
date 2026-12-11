import { useEffect, useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";
import socket from "../socket";

export default function Navbar() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const [online, setOnline] = useState(socket.connected);

  useEffect(() => {
    const up = () => setOnline(true);
    const down = () => setOnline(false);
    socket.on("connect", up);
    socket.on("disconnect", down);
    return () => {
      socket.off("connect", up);
      socket.off("disconnect", down);
    };
  }, []);

  return (
    <header className="navbar">
      <Link to="/" className="brand">🚗 DriveEasy</Link>
      <nav>
        <NavLink to="/" end>Cars</NavLink>
        {user && <NavLink to="/my-bookings">My bookings</NavLink>}
        {user?.role === "admin" && <NavLink to="/admin">Admin</NavLink>}
      </nav>
      <div className="nav-right">
        <span className={`live ${online ? "on" : "off"}`} title="Real-time connection">
          <i /> {online ? "Live" : "Offline"}
        </span>
        {user ? (
          <>
            <span className="muted">Hi, {user.name.split(" ")[0]}</span>
            <button className="btn small ghost" onClick={() => { logout(); nav("/"); }}>Log out</button>
          </>
        ) : (
          <>
            <Link className="btn small ghost" to="/login">Log in</Link>
            <Link className="btn small" to="/register">Sign up</Link>
          </>
        )}
      </div>
    </header>
  );
}
