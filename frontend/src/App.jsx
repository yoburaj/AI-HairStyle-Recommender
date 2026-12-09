import { useEffect } from "react";
import { BrowserRouter, Route, Routes, useLocation } from "react-router-dom";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import AdminDashboardPage from "./pages/AdminDashboardPage";
import {
  ForgotPasswordPage,
  LoginPage,
  RegisterPage,
  ResetPasswordPage,
} from "./pages/AuthPages";
import BookingPage from "./pages/BookingPage";
import CustomerDashboardPage from "./pages/CustomerDashboardPage";
import FaceAnalysisPage from "./pages/FaceAnalysisPage";
import HomePage from "./pages/HomePage";
import StylesAndRecommendationsPage from "./pages/StylesAndRecommendationsPage";
import VirtualPreviewPage from "./pages/VirtualPreviewPage";

function AppShell() {
  const location = useLocation();

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  }, [location.pathname]);

  return (
    <div className="flex min-h-screen flex-col bg-ivory">
      <Navbar />
      <div
        key={`bar-${location.pathname}`}
        className="route-progress-bar pointer-events-none fixed left-0 right-0 top-0 z-50 h-0.5 bg-gradient-to-r from-gold-dark via-gold-light to-gold"
      />
      <main className="flex-1">
        <div key={location.pathname} className="page-transition">
          <Routes location={location}>
            <Route path="/" element={<HomePage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
            <Route path="/reset-password" element={<ResetPasswordPage />} />
            <Route path="/styles" element={<StylesAndRecommendationsPage />} />
            <Route path="/book" element={<BookingPage />} />

            <Route
              path="/analyze"
              element={
                <ProtectedRoute>
                  <FaceAnalysisPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/preview"
              element={
                <ProtectedRoute>
                  <VirtualPreviewPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <CustomerDashboardPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin"
              element={
                <ProtectedRoute requireAdmin>
                  <AdminDashboardPage />
                </ProtectedRoute>
              }
            />
          </Routes>
        </div>
      </main>
      <footer className="border-t border-neutral-800 bg-obsidian py-6 text-center text-xs text-neutral-400">
        © {new Date().getFullYear()} TRIMORA 
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppShell />
    </BrowserRouter>
  );
}
