import { useEffect, useRef, useState } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import { Filters } from '../components/Filters.jsx';
import {
  CloseIcon,
  ComparisonIcon,
  ExplainIcon,
  ForecastIcon,
  InventoryIcon,
  MenuToggleIcon,
  OverviewIcon,
} from '../components/Icons.jsx';
import { useApp } from '../context/AppContext.jsx';
import { END_DATE, START_DATE, displayDate } from '../utils/contract.js';

const NAV_GROUPS = [
  {
    title: 'Tổng quan & Dự báo',
    items: [
      { to: '/', label: 'Tổng quan', icon: OverviewIcon },
      { to: '/forecast', label: 'Dự báo 28 ngày', icon: ForecastIcon },
    ],
  },
  {
    title: 'Phân tích & Tồn kho',
    items: [
      { to: '/comparison', label: 'So sánh mô hình', icon: ComparisonIcon },
      { to: '/explain', label: 'Explainable AI', icon: ExplainIcon },
      { to: '/inventory', label: 'Tồn kho', icon: InventoryIcon },
    ],
  },
];

function BrandLogo({ collapsed = false }) {
  return (
    <div className={`flex items-center gap-3 ${collapsed ? 'justify-center' : ''}`}>
      <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-brand text-white shadow-sm">
        <ComparisonIcon className="h-5 w-5" />
      </span>
      {!collapsed && (
        <div className="min-w-0">
          <p className="truncate text-base font-bold tracking-tight text-white">
            VietRetail <span className="text-teal-300">AI</span>
          </p>
          <p className="truncate text-[11px] font-medium text-slate-400">Research Dashboard</p>
        </div>
      )}
    </div>
  );
}

function SidebarNav({ collapsed = false, onNavigate }) {
  return (
    <nav aria-label="Điều hướng chính" className="space-y-6">
      {NAV_GROUPS.map((group) => (
        <div key={group.title}>
          <p
            className={`mb-2 px-3 text-[11px] font-semibold uppercase tracking-wider text-slate-400 ${
              collapsed ? 'text-center' : ''
            }`}
            title={collapsed ? group.title : undefined}
          >
            {collapsed ? '•••' : group.title}
          </p>
          <ul className="space-y-1">
            {group.items.map(({ to, label, icon: Icon }) => (
              <li key={to}>
                <NavLink
                  end={to === '/'}
                  to={to}
                  onClick={onNavigate}
                  title={collapsed ? label : undefined}
                  aria-label={collapsed ? label : undefined}
                  className={({ isActive }) =>
                    `flex min-h-[42px] items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                      collapsed ? 'justify-center px-2' : ''
                    } ${
                      isActive
                        ? 'bg-teal-500/15 text-teal-300 ring-1 ring-inset ring-teal-400/30'
                        : 'text-slate-300 hover:bg-white/5 hover:text-white'
                    }`
                  }
                >
                  {({ isActive }) => (
                    <>
                      <Icon className={`h-5 w-5 shrink-0 ${isActive ? 'text-teal-300' : 'text-slate-400'}`} />
                      {!collapsed && <span className="truncate">{label}</span>}
                    </>
                  )}
                </NavLink>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </nav>
  );
}

export default function DashboardLayout() {
  const { mode, selection } = useApp();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const menuButtonRef = useRef(null);

  useEffect(() => {
    setMobileOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    if (!mobileOpen) return undefined;
    const onKeyDown = (event) => {
      if (event.key === 'Escape') {
        setMobileOpen(false);
        menuButtonRef.current?.focus();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [mobileOpen]);

  const isMock = mode === 'mock';
  const periodLabel = `${displayDate(START_DATE)} – ${displayDate(END_DATE)}`;

  return (
    <div className="flex min-h-screen bg-canvas text-slate-900">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-[60] focus:rounded-lg focus:bg-sidebar focus:px-4 focus:py-2.5 focus:text-sm focus:font-semibold focus:text-white focus:shadow-lg"
      >
        Chuyển tới nội dung chính
      </a>

      {/* Desktop Left Sidebar */}
      <aside
        className={`hidden shrink-0 flex-col justify-between border-r border-slate-800 bg-sidebar text-slate-100 transition-[width] duration-200 lg:sticky lg:top-0 lg:flex lg:h-screen ${
          collapsed ? 'w-[84px]' : 'w-[244px]'
        }`}
      >
        <div className="flex-1 overflow-y-auto px-3.5 py-5">
          <div className="mb-7 px-1.5">
            <BrandLogo collapsed={collapsed} />
          </div>
          <SidebarNav collapsed={collapsed} />
        </div>

        {!collapsed && (
          <div className="border-t border-slate-800/90 p-4">
            <div className="rounded-xl border border-slate-700/80 bg-slate-800/60 p-3.5 text-xs text-slate-300">
              <p className="font-semibold text-white">Cửa sổ đánh giá cố định</p>
              <p className="mt-1 text-slate-300">Origin: d_1885 (27/03/2016)</p>
              <p className="mt-0.5 text-slate-300">Horizon: 28 ngày · {periodLabel}</p>
              <p className="mt-2 text-[11px] text-slate-400">API Contract v1.1.0</p>
            </div>
          </div>
        )}
      </aside>

      {/* Main Column */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Sticky Top Header Bar */}
        <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur-sm">
          <div className="mx-auto flex max-w-[1440px] items-center justify-between gap-3 px-4 py-3 sm:px-6">
            <div className="flex items-center gap-3">
              {/* Desktop Sidebar Toggle */}
              <button
                type="button"
                onClick={() => setCollapsed((c) => !c)}
                aria-expanded={!collapsed}
                aria-label={collapsed ? 'Mở rộng thanh điều hướng' : 'Thu gọn thanh điều hướng'}
                className="hidden h-10 w-10 items-center justify-center rounded-[10px] border border-slate-200 bg-white text-slate-600 transition-colors hover:bg-slate-50 hover:text-slate-900 lg:inline-flex"
              >
                <MenuToggleIcon className="h-4 w-4" />
              </button>

              {/* Mobile Menu Button */}
              <button
                ref={menuButtonRef}
                type="button"
                onClick={() => setMobileOpen((open) => !open)}
                aria-expanded={mobileOpen}
                aria-controls="mobile-nav"
                className="inline-flex min-h-[40px] items-center gap-2 rounded-[10px] border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 lg:hidden"
              >
                {mobileOpen ? <CloseIcon className="h-4 w-4" /> : <MenuToggleIcon className="h-4 w-4" />}
                <span>Menu</span>
              </button>

              {/* Mobile Compact Brand */}
              <div className="flex items-center gap-2 lg:hidden">
                <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand text-white">
                  <ComparisonIcon className="h-4 w-4" />
                </span>
                <span className="text-sm font-bold text-slate-900">
                  VietRetail <span className="text-brand">AI</span>
                </span>
              </div>

              {/* Desktop Context Label */}
              <div className="hidden items-center gap-2 text-xs text-slate-500 lg:flex">
                <span className="font-medium text-slate-700">Phạm vi thời gian:</span>
                <span className="rounded-md bg-slate-100 px-2 py-1 font-medium text-slate-700 tabular-nums">
                  {periodLabel} (28 ngày)
                </span>
                {selection.store_id && selection.item_id && (
                  <span className="rounded-md bg-teal-50 px-2 py-1 font-medium text-teal-800">
                    {selection.store_id} / {selection.item_id}
                  </span>
                )}
              </div>
            </div>

            {/* Right Status Indicator */}
            <div className="flex items-center gap-2">
              <span
                className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-semibold ring-1 ring-inset ${
                  isMock
                    ? 'bg-amber-50 text-amber-900 ring-amber-600/20'
                    : 'bg-teal-50 text-teal-900 ring-teal-600/20'
                }`}
              >
                <span
                  className={`h-2 w-2 rounded-full ${isMock ? 'bg-amber-500' : 'bg-brand'}`}
                  aria-hidden="true"
                />
                <span>{isMock ? 'MOCK · Giả lập' : 'Historical Replay · M5'}</span>
              </span>
            </div>
          </div>

          {/* Mobile In-Flow Navigation Drawer */}
          {mobileOpen && (
            <div id="mobile-nav" className="border-t border-slate-200 bg-sidebar px-4 py-4 text-slate-100 lg:hidden">
              <SidebarNav onNavigate={() => setMobileOpen(false)} />
              <p className="mt-4 border-t border-slate-800 pt-3 text-xs text-slate-400">
                Origin d_1885 · {periodLabel} · 28 ngày · API Contract v1.1.0
              </p>
            </div>
          )}
        </header>

        {/* Main Workspace */}
        <main id="main-content" tabIndex={-1} className="mx-auto w-full max-w-[1440px] flex-1 space-y-5 p-4 focus:outline-none sm:p-6">
          {/* Source & Horizon Banner */}
          <div
            role="status"
            className={`flex flex-col gap-1.5 rounded-2xl border px-4 py-3 text-sm sm:flex-row sm:items-center sm:justify-between ${
              isMock
                ? 'border-amber-300/90 bg-amber-50/90 text-amber-950'
                : 'border-teal-200 bg-teal-50/90 text-teal-950'
            }`}
          >
            <div>
              <p className="font-semibold">
                {isMock
                  ? 'MOCK — Dữ liệu giả lập, không phải kết quả nghiên cứu'
                  : 'Historical Replay — Tái hiện dự báo lịch sử Walmart M5'}
              </p>
              <p className="text-xs opacity-90">
                {periodLabel} · Horizon 28 ngày (d_1886–d_1913) · Không phải dự báo thời gian thực
              </p>
            </div>
            <span className="shrink-0 text-xs font-medium opacity-80">
              Mode API: <code className="font-mono font-semibold">{mode}</code>
            </span>
          </div>

          <Filters />

          <Outlet />

          <footer className="border-t border-slate-200 pt-4 text-xs text-slate-500">
            VietRetail AI · API Contract 1.1.0 · Mô phỏng không phải hiệu quả kinh doanh thực tế.
          </footer>
        </main>
      </div>
    </div>
  );
}
