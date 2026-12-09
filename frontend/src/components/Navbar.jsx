import { useEffect, useState } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import { LogOut, Menu, Scissors, ShieldCheck, Sparkles, User, X } from "lucide-react";
import { logout } from "../store/authSlice";
import BrandLogo from "./BrandLogo";

export default function Navbar() {
  const { user } = useSelector((state) => state.auth);
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    setMobileOpen(false);
  }, [location.pathname]);

  const handleLogout = () => {
    setMobileOpen(false);
    dispatch(logout());
    navigate("/login");
  };

  const navLinkClass = ({ isActive }) =>
    `font-sans text-sm font-medium transition ${
      isActive ? "text-gold" : "text-neutral-300 hover:text-white"
    }`;

  const renderNavLinks = (mobile = false) => {
    const linkClass = ({ isActive }) =>
      mobile
        ? `block rounded-lg px-3 py-2 font-sans text-sm font-medium transition ${
            isActive ? "bg-gold/15 text-gold" : "text-neutral-200 hover:bg-neutral-800 hover:text-white"
          }`
        : navLinkClass({ isActive });

    return (
      <>
        <NavLink to="/analyze" className={linkClass}>
          <span className="inline-flex items-center gap-1.5">
            <Sparkles className="h-3.5 w-3.5 text-gold" /> AI Face Scan
          </span>
        </NavLink>
        <NavLink to="/styles" className={linkClass}>
          Hairstyles & AI Picks
        </NavLink>
        <NavLink to="/preview" className={linkClass}>
          Virtual Preview
        </NavLink>
        <NavLink to="/book" className={linkClass}>
          <span className="inline-flex items-center gap-1.5">
            <Scissors className="h-3.5 w-3.5 text-gold" /> Book Appointment
          </span>
        </NavLink>
        {user && (
          <NavLink to="/dashboard" className={linkClass}>
            My Dashboard
          </NavLink>
        )}
        {user?.role === "admin" && (
          <NavLink to="/admin" className={linkClass}>
            <span className="inline-flex items-center gap-1 text-gold">
              <ShieldCheck className="h-3.5 w-3.5" /> Admin
            </span>
          </NavLink>
        )}
      </>
    );
  };

  return (
    <header className="sticky top-0 z-40 border-b border-neutral-800 bg-obsidian/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6">
        <Link to="/" className="flex items-center">
          <BrandLogo />
        </Link>

        <nav className="hidden items-center gap-6 md:flex">{renderNavLinks(false)}</nav>

        <div className="flex items-center gap-2 sm:gap-3">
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
                type="button"
                onClick={handleLogout}
                className="hidden items-center gap-1.5 rounded-lg border border-neutral-700 px-3 py-1.5 font-sans text-xs font-semibold text-neutral-300 transition hover:border-red-500 hover:text-red-400 sm:inline-flex"
              >
                <LogOut className="h-3.5 w-3.5" />
                Logout
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="hidden font-sans text-sm font-medium text-neutral-300 transition hover:text-white sm:inline-block"
              >
                Sign In
              </Link>
              <Link to="/register" className="btn-gold hidden px-4 py-2 text-xs sm:inline-flex">
                Get Started
              </Link>
            </>
          )}

          <button
            type="button"
            onClick={() => setMobileOpen((prev) => !prev)}
            aria-label={mobileOpen ? "Close navigation menu" : "Open navigation menu"}
            aria-expanded={mobileOpen}
            className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-neutral-700 text-neutral-200 transition hover:border-gold hover:text-gold md:hidden"
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="border-t border-neutral-800 bg-obsidian px-4 py-4 md:hidden">
          <nav className="space-y-1">{renderNavLinks(true)}</nav>
          <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-neutral-800 pt-4">
            {user ? (
              <>
                <Link
                  to="/dashboard"
                  className="inline-flex items-center gap-2 rounded-lg border border-neutral-700 px-3 py-2 text-xs font-medium text-neutral-200"
                >
                  <User className="h-3.5 w-3.5 text-gold" />
                  {user.full_name}
                </Link>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-neutral-700 px-3 py-2 font-sans text-xs font-semibold text-red-400"
                >
                  <LogOut className="h-3.5 w-3.5" />
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link
                  to="/login"
                  className="rounded-lg border border-neutral-700 px-4 py-2 font-sans text-xs font-medium text-neutral-200"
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
      )}
    </header>
  );
}
