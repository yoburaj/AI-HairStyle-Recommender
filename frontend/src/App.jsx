import { BrowserRouter, Route, Routes } from "react-router-dom";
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

export default function App() {
  return (
    <BrowserRouter>
      <div className="flex min-h-screen flex-col bg-ivory">
        <Navbar />
        <main className="flex-1">
          <Routes>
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
        </main>
        <footer className="border-t border-neutral-800 bg-obsidian py-6 text-center text-xs text-neutral-400">
          © {new Date().getFullYear()} Atelier Crown AI Barber Studio • Precision Grooming & Razorpay Secured
        </footer>
      </div>
    </BrowserRouter>
  );
}
