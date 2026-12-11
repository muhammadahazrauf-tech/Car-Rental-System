import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { errMsg } from "../api";
import { useAuth } from "../context/AuthContext.jsx";

export default function Auth({ mode }) {
  const isLogin = mode === "login";
  const { login, register } = useAuth();
  const nav = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const user = isLogin
        ? await login(form.email, form.password)
        : await register(form.name, form.email, form.password);
      nav(user.role === "admin" ? "/admin" : "/");
    } catch (err) {
      setError(errMsg(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth card">
      <h2>{isLogin ? "Welcome back" : "Create your account"}</h2>
      <form onSubmit={submit}>
        {!isLogin && (
          <label>Full name
            <input value={form.name} onChange={set("name")} required />
          </label>
        )}
        <label>Email
          <input type="email" value={form.email} onChange={set("email")} required />
        </label>
        <label>Password
          <input type="password" value={form.password} onChange={set("password")} minLength={6} required />
        </label>
        {error && <p className="error">{error}</p>}
        <button className="btn full" disabled={busy}>
          {busy ? "Please wait..." : isLogin ? "Log in" : "Sign up"}
        </button>
      </form>
      <p className="muted small center">
        {isLogin ? (<>No account? <Link to="/register">Sign up</Link></>) : (<>Already have one? <Link to="/login">Log in</Link></>)}
      </p>
    </div>
  );
}
