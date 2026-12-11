import { Navigate, Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import AiAssistant from "./components/AiAssistant.jsx";
import Cars from "./pages/Cars.jsx";
import Auth from "./pages/Auth.jsx";
import MyBookings from "./pages/MyBookings.jsx";
import Admin from "./pages/Admin.jsx";
import { useAuth } from "./context/AuthContext.jsx";
import { useToast } from "./context/ToastContext.jsx";
import useLive from "./hooks/useLive.js";

function Protected({ children, admin = false }) {
  const { user, loading } = useAuth();
  if (loading) return <p className="center muted">Loading...</p>;
  if (!user) return <Navigate to="/login" replace />;
  if (admin && user.role !== "admin") return <Navigate to="/" replace />;
  return children;
}

export default function App() {
  const { push } = useToast();
  useLive("notification", (d) => push(d.message, "live"));

  return (
    <>
      <Navbar />
      <main className="container">
        <Routes>
          <Route path="/" element={<Cars />} />
          <Route path="/login" element={<Auth mode="login" />} />
          <Route path="/register" element={<Auth mode="register" />} />
          <Route path="/my-bookings" element={<Protected><MyBookings /></Protected>} />
          <Route path="/admin" element={<Protected admin><Admin /></Protected>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <AiAssistant />
    </>
  );
}
