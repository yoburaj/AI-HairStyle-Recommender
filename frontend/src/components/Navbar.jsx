import { Link, NavLink, useNavigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import { Crown, LogOut, Scissors, ShieldCheck, Sparkles, User } from "lucide-react";
import { logout } from "../store/authSlice";

export default function Navbar() {
  const { user } = useSelector((state) => state.auth);
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const handleLogout = () => {
    dispatch(logout());
    navigate("/login");
  };

  const navLinkClass = ({ isActive }) =>
    `font-sans text-sm font-medium transition ${
      isActive ? "text-gold" : "text-neutral-300 hover:text-white"
    }`;

  return (
    <header className="sticky top-0 z-40 border-b border-neutral-800 bg-obsidian/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gold text-obsidian">
            <Crown className="h-5 w-5" />
          </div>
          <div>
            <span className="font-display text-lg font-semibold tracking-wider text-white">
              TRIM<span className="text-gold">ORA</span>
            </span>
            <p className="text-[10px] tracking-wide text-neutral-400">
              Find your style. Own your look.
            </p>
          </div>
        </Link>

        <nav className="hidden items-center gap-6 md:flex">
          <NavLink to="/analyze" className={navLinkClass}>
            <span className="inline-flex items-center gap-1.5">
              <Sparkles className="h-3.5 w-3.5 text-gold" /> AI Face Scan
            </span>
          </NavLink>
          <NavLink to="/styles" className={navLinkClass}>
            Hairstyles & AI Picks
          </NavLink>
          <NavLink to="/preview" className={navLinkClass}>
            Virtual Preview
          </NavLink>
          <NavLink to="/book" className={navLinkClass}>
            <span className="inline-flex items-center gap-1.5">
              <Scissors className="h-3.5 w-3.5 text-gold" /> Book Appointment
            </span>
          </NavLink>
          {user && (
            <NavLink to="/dashboard" className={navLinkClass}>
              My Dashboard
            </NavLink>
          )}
          {user?.role === "admin" && (
            <NavLink to="/admin" className={navLinkClass}>
              <span className="inline-flex items-center gap-1 text-gold">
                <ShieldCheck className="h-3.5 w-3.5" /> Admin
              </span>
            </NavLink>
          )}
        </nav>

        <div className="flex items-center gap-3">
          {user ? (
            <>
              <Link
                to="/dashboard"
                className="hidden items-center gap-2 rounded-lg border border-neutral-700 px-3 py-1.5 text-xs font-medium text-neutral-200 hover:border-gold sm:inline-flex"
              >
                <User className="h-3.5 w-3.5 text-gold" />
                {user.full_name}
              </Link>
              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-1.5 rounded-lg border border-neutral-700 px-3 py-1.5 font-sans text-xs font-semibold text-neutral-300 transition hover:border-red-500 hover:text-red-400"
              >
                <LogOut className="h-3.5 w-3.5" />
                Logout
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="font-sans text-sm font-medium text-neutral-300 transition hover:text-white"
              >
                Sign In
              </Link>
              <Link to="/register" className="btn-gold px-4 py-2 text-xs">
                Get Started
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
