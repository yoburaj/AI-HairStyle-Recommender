import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Eye, EyeOff } from "lucide-react";
import axiosClient from "../api/axiosClient";
import { clearAuthError, loginUser, registerUser } from "../store/authSlice";
import { extractErrorMessage } from "../utils/errorUtils";

function PasswordInput({ value, onChange, placeholder, minLength, required = true }) {
  const [visible, setVisible] = useState(false);

  return (
    <div className="relative">
      <input
        type={visible ? "text" : "password"}
        required={required}
        minLength={minLength}
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        className="input-luxury pr-10"
      />
      <button
        type="button"
        onClick={() => setVisible((prev) => !prev)}
        aria-label={visible ? "Hide password" : "Show password"}
        aria-pressed={visible}
        className="absolute inset-y-0 right-0 flex items-center px-3 text-neutral-500 transition hover:text-obsidian"
      >
        {visible ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
      </button>
    </div>
  );
}

export function LoginPage() {
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const { loading, error } = useSelector((state) => state.auth);
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTo = location.state?.from?.pathname || "/dashboard";

  useEffect(() => {
    dispatch(clearAuthError());
  }, [dispatch]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const res = await dispatch(loginUser({ identifier, password }));
    if (loginUser.fulfilled.match(res)) {
      navigate(res.payload.user.role === "admin" ? "/admin" : redirectTo, { replace: true });
    }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-16">
      <div className="card-luxury p-8">
        <h1 className="font-display text-2xl font-semibold text-obsidian">Welcome Back</h1>
        <p className="mt-1 text-sm text-neutral-500">Sign in with your email or mobile number</p>

        {error && (
          <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-neutral-600">
              Email or Mobile Number
            </label>
            <input
              type="text"
              required
              value={identifier}
              onChange={(e) => {
                dispatch(clearAuthError());
                setIdentifier(e.target.value);
              }}
              placeholder="Enter your email or mobile number"
              className="input-luxury"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-neutral-600">
              Password
            </label>
            <PasswordInput
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
            />
          </div>
          <div className="flex justify-end">
            <Link to="/forgot-password" className="text-xs font-medium text-gold-dark hover:underline">
              Forgot password?
            </Link>
          </div>
          <button type="submit" disabled={loading} className="btn-gold w-full">
            {loading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-neutral-600">
          New to TRIMORA?{" "}
          <Link to="/register" className="font-semibold text-obsidian underline decoration-gold">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}

export function RegisterPage() {
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    password: "",
    gender: "male",
    preferred_hair_type: "wavy",
  });
  const { loading, error } = useSelector((state) => state.auth);
  const dispatch = useDispatch();
  const navigate = useNavigate();

  useEffect(() => {
    dispatch(clearAuthError());
  }, [dispatch]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const res = await dispatch(registerUser(form));
    if (registerUser.fulfilled.match(res)) {
      navigate("/analyze", { replace: true });
    }
  };

  return (
    <div className="mx-auto max-w-lg px-4 py-12">
      <div className="card-luxury p-8">
        <h1 className="font-display text-2xl font-semibold text-obsidian">Create Your Account</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Unlock AI face-shape diagnostics, virtual previews & instant bookings
        </p>

        {error && (
          <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
              Full Name
            </label>
            <input
              type="text"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              placeholder="Enter your full name"
              className="input-luxury"
            />
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                Email
              </label>
              <input
                type="email"
                required
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                placeholder="Enter your email"
                className="input-luxury"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                Mobile Number
              </label>
              <input
                type="tel"
                required
                minLength={8}
                maxLength={20}
                pattern="^\+?[0-9\-\s]{8,20}$"
                title="Enter 8 to 20 digits (optional leading +)"
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                placeholder="Enter your mobile number"
                className="input-luxury"
              />
            </div>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                Hair Type
              </label>
              <select
                value={form.preferred_hair_type}
                onChange={(e) => setForm({ ...form, preferred_hair_type: e.target.value })}
                className="input-luxury"
              >
                <option value="straight">Straight</option>
                <option value="wavy">Wavy</option>
                <option value="curly">Curly</option>
                <option value="coily">Coily</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                Password (min 8 chars)
              </label>
              <PasswordInput
                minLength={8}
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                placeholder="Enter your password"
              />
            </div>
          </div>
          <button type="submit" disabled={loading} className="btn-gold w-full">
            {loading ? "Creating Account..." : "Register & Continue"}
          </button>
        </form>
        <p className="mt-6 text-center text-sm text-neutral-600">
          Already have an account?{" "}
          <Link to="/login" className="font-semibold text-obsidian underline decoration-gold">
            Sign In
          </Link>
        </p>
      </div>
    </div>
  );
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [devToken, setDevToken] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMsg("");
    setMessage("");
    setSubmitting(true);
    try {
      const { data } = await axiosClient.post("/auth/forgot-password", { email });
      setMessage(data.message);
      if (data.reset_token) setDevToken(data.reset_token);
    } catch (err) {
      setErrorMsg(extractErrorMessage(err, "Failed to request reset token."));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-16">
      <div className="card-luxury p-8">
        <h1 className="font-display text-2xl font-semibold">Forgot Password</h1>
        {errorMsg && (
          <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-700">
            {errorMsg}
          </div>
        )}
        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <input
            type="email"
            required
            placeholder="Enter your registered email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="input-luxury"
          />
          <button type="submit" disabled={submitting} className="btn-gold w-full">
            {submitting ? "Requesting..." : "Request Reset Token"}
          </button>
        </form>
        {message && <p className="mt-4 text-sm text-emerald-700">{message}</p>}
        {devToken && (
          <div className="mt-3 rounded-lg bg-neutral-100 p-3 text-xs">
            Dev Reset Token: <code className="break-all font-mono">{devToken}</code>
            <Link to="/reset-password" className="mt-2 block font-semibold text-gold-dark underline">
              Proceed to Reset Password →
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}

export function ResetPasswordPage() {
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [statusMsg, setStatusMsg] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMsg("");
    setStatusMsg("");
    setSubmitting(true);
    try {
      const { data } = await axiosClient.post("/auth/reset-password", {
        token,
        new_password: newPassword,
      });
      setStatusMsg(data.message);
    } catch (err) {
      setErrorMsg(extractErrorMessage(err, "Failed to reset password."));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-16">
      <div className="card-luxury p-8">
        <h1 className="font-display text-2xl font-semibold">Reset Password</h1>
        {errorMsg && (
          <div className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-700">
            {errorMsg}
          </div>
        )}
        {statusMsg && <p className="mt-3 text-sm text-emerald-700">{statusMsg}</p>}
        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <input
            type="text"
            required
            placeholder="Paste reset token"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            className="input-luxury"
          />
          <PasswordInput
            minLength={8}
            placeholder="New password (min 8 chars)"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
          />
          <button type="submit" disabled={submitting} className="btn-gold w-full">
            {submitting ? "Updating..." : "Update Password"}
          </button>
        </form>
        <p className="mt-5 text-center text-sm text-neutral-600">
          <Link to="/login" className="font-semibold text-obsidian underline decoration-gold">
            Back to Sign In
          </Link>
        </p>
      </div>
    </div>
  );
}
