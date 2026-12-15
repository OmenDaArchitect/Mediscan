import { clsx } from "clsx";
import { History, LayoutDashboard, Menu, X } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useLocation } from "react-router";
import { ApiStatusIndicator } from "../components/shared/ApiStatusIndicator";
import { MODULE_META, MODULE_ORDER } from "../features/moduleMeta";

function Logo() {
  return (
    <Link to="/" className="group flex items-center gap-3 rounded-xl" aria-label="MEDISCAN home">
      <span className="grid size-10 place-items-center rounded-xl bg-forest shadow-sm transition-transform duration-300 group-hover:rotate-[-6deg]">
        <svg viewBox="0 0 32 32" className="size-6" aria-hidden>
          <path d="M5 17h5l2.5-8 4.5 14 2.5-8H27" fill="none" stroke="#F4B860" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </span>
      <span className="leading-tight">
        <span className="block text-[1.05rem] font-extrabold tracking-[0.14em] text-ink">MEDISCAN</span>
        <span className="block text-[0.7rem] font-medium tracking-wide text-ink-subtle">Unified analysis platform</span>
      </span>
    </Link>
  );
}

const navItemClass = ({ isActive }: { isActive: boolean }) =>
  clsx(
    "group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200",
    isActive ? "bg-forest text-white shadow-sm" : "text-ink-muted hover:bg-sand hover:text-ink",
  );

function Navigation({ onNavigate }: { onNavigate?: () => void }) {
  return (
    <nav aria-label="Main" className="flex flex-col gap-1">
      <NavLink to="/" end className={navItemClass} onClick={onNavigate}>
        <LayoutDashboard className="size-[1.15rem]" aria-hidden /> Dashboard
      </NavLink>
      <NavLink to="/history" className={navItemClass} onClick={onNavigate}>
        <History className="size-[1.15rem]" aria-hidden /> History
      </NavLink>
      <p className="mt-6 mb-2 px-3 text-[0.7rem] font-semibold uppercase tracking-[0.14em] text-ink-subtle">Modules</p>
      {MODULE_ORDER.map((id) => {
        const meta = MODULE_META[id];
        const Icon = meta.icon;
        return (
          <NavLink key={id} to={meta.path} className={navItemClass} onClick={onNavigate}>
            {({ isActive }) => (
              <>
                <span className={clsx("grid size-7 place-items-center rounded-lg transition-colors",
                  isActive ? "bg-white/15" : clsx(meta.accent.bg, meta.accent.text))}>
                  <Icon className="size-4" aria-hidden />
                </span>
                MEDISCAN {meta.shortName.toUpperCase()}
              </>
            )}
          </NavLink>
        );
      })}
    </nav>
  );
}

function SidebarFooter() {
  return (
    <div className="space-y-3 rounded-2xl bg-sand/70 p-4">
      <ApiStatusIndicator />
      <p className="text-xs leading-relaxed text-ink-muted">
        Educational prototype. Not for diagnosis, certification or professional decisions.
      </p>
    </div>
  );
}

export function AppShell() {
  const [menuOpen, setMenuOpen] = useState(false);
  const location = useLocation();

  // Close the mobile menu after navigating, and on Escape.
  useEffect(() => setMenuOpen(false), [location.pathname]);
  useEffect(() => {
    if (!menuOpen) return;
    const onKey = (event: KeyboardEvent) => event.key === "Escape" && setMenuOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [menuOpen]);

  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-[17rem_1fr] print:block">
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-lg focus:bg-surface focus:px-4 focus:py-2 focus:shadow-lg">
        Skip to content
      </a>

      {/* Desktop sidebar */}
      <aside className="sticky top-0 hidden print:hidden h-dvh flex-col justify-between border-r border-line bg-ivory/80 p-5 backdrop-blur lg:flex">
        <div className="space-y-8">
          <Logo />
          <Navigation />
        </div>
        <SidebarFooter />
      </aside>

      {/* Mobile top bar */}
      <header className="sticky top-0 z-30 flex print:hidden items-center justify-between border-b border-line bg-ivory/90 px-4 py-3 backdrop-blur lg:hidden">
        <Logo />
        <button
          type="button"
          onClick={() => setMenuOpen(true)}
          aria-label="Open navigation menu"
          aria-expanded={menuOpen}
          aria-controls="mobile-nav"
          className="grid size-10 place-items-center rounded-xl text-ink ring-1 ring-line hover:bg-sand"
        >
          <Menu className="size-5" aria-hidden />
        </button>
      </header>

      {/* Mobile drawer */}
      {menuOpen && (
        <div className="fixed inset-0 z-40 lg:hidden" role="dialog" aria-modal="true" aria-label="Navigation">
          <button type="button" aria-label="Close menu" tabIndex={-1}
            className="absolute inset-0 bg-ink/30 backdrop-blur-[2px]" onClick={() => setMenuOpen(false)} />
          <div id="mobile-nav" className="absolute inset-y-0 left-0 flex w-72 max-w-[85vw] animate-rise flex-col justify-between bg-ivory p-5 shadow-2xl">
            <div className="space-y-8">
              <div className="flex items-center justify-between">
                <Logo />
                <button type="button" autoFocus onClick={() => setMenuOpen(false)} aria-label="Close navigation menu"
                  className="grid size-9 place-items-center rounded-lg hover:bg-sand">
                  <X className="size-5" aria-hidden />
                </button>
              </div>
              <Navigation onNavigate={() => setMenuOpen(false)} />
            </div>
            <SidebarFooter />
          </div>
        </div>
      )}

      <div className="flex min-w-0 flex-col">
        <main id="main" className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-8 lg:px-12 lg:py-12 print:max-w-none print:p-0">
          <Outlet />
        </main>
        <footer className="border-t border-line px-4 print:hidden py-6 sm:px-8 lg:px-12">
          <div className="mx-auto flex max-w-6xl flex-col gap-2 text-xs text-ink-subtle sm:flex-row sm:items-center sm:justify-between">
            <p>© {new Date().getFullYear()} MEDISCAN · Educational prototype · v0.1.0</p>
            <p>Not a replacement for clinical, laboratory or engineering professionals or specialist software.</p>
          </div>
        </footer>
      </div>
    </div>
  );
}
