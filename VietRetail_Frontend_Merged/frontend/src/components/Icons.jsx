export function OverviewIcon({ className = 'h-5 w-5' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <rect x="3.5" y="3.5" width="7" height="7" rx="1.5" />
      <rect x="13.5" y="3.5" width="7" height="7" rx="1.5" />
      <rect x="3.5" y="13.5" width="7" height="7" rx="1.5" />
      <rect x="13.5" y="13.5" width="7" height="7" rx="1.5" />
    </svg>
  );
}

export function ForecastIcon({ className = 'h-5 w-5' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M3.5 19.5h17" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 15l4.5-4.5 4 3 6-7" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M16 6.5h3v3" />
    </svg>
  );
}

export function ComparisonIcon({ className = 'h-5 w-5' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M4 20h16" />
      <rect x="6" y="10" width="3.5" height="7" rx="1" />
      <rect x="11.25" y="5" width="3.5" height="12" rx="1" />
      <rect x="16.5" y="8" width="3.5" height="9" rx="1" />
    </svg>
  );
}

export function ExplainIcon({ className = 'h-5 w-5' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 3l8 4.5-8 4.5-8-4.5L12 3z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M4 12l8 4.5 8-4.5" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M4 16.5l8 4.5 8-4.5" />
    </svg>
  );
}

export function InventoryIcon({ className = 'h-5 w-5' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 3.5l7.5 4.25v8.5L12 20.5l-7.5-4.25v-8.5L12 3.5z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 12l7.5-4.25M12 12v8.5M12 12L4.5 7.75" />
    </svg>
  );
}

export function MenuToggleIcon({ className = 'h-4 w-4' }) {
  return (
    <svg className={className} viewBox="0 0 18 14" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path strokeLinecap="round" d="M1.5 2h15M1.5 7h10M1.5 12h15" />
    </svg>
  );
}

export function CloseIcon({ className = 'h-4 w-4' }) {
  return (
    <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path strokeLinecap="round" d="M5 5l10 10M15 5L5 15" />
    </svg>
  );
}

export function SearchIcon({ className = 'h-4 w-4' }) {
  return (
    <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <circle cx="9" cy="9" r="5.5" />
      <path strokeLinecap="round" d="M13.2 13.2L17 17" />
    </svg>
  );
}

export function StoreIcon({ className = 'h-5 w-5' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M4 9.5l1.5-5h13l1.5 5a2.5 2.5 0 01-2.5 2.5 2.5 2.5 0 01-2.5-2.5 2.5 2.5 0 01-5 0 2.5 2.5 0 01-2.5 2.5A2.5 2.5 0 014 9.5z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M5.5 12v7.5h13V12M9.5 19.5v-4.5h5v4.5" />
    </svg>
  );
}

export function TagIcon({ className = 'h-5 w-5' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M12.5 4H5.5A1.5 1.5 0 004 5.5v7l7.5 7.5a2 2 0 002.83 0l5.67-5.67a2 2 0 000-2.83L12.5 4z" />
      <circle cx="8.5" cy="8.5" r="1" fill="currentColor" />
    </svg>
  );
}

export function CalendarIcon({ className = 'h-5 w-5' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <rect x="4" y="5.5" width="16" height="14.5" rx="2" />
      <path strokeLinecap="round" d="M8 3.5v4M16 3.5v4M4 10h16" />
    </svg>
  );
}

export function AlertIcon({ className = 'h-5 w-5' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <path strokeLinecap="round" d="M12 8v5" />
      <circle cx="12" cy="16" r="0.8" fill="currentColor" />
    </svg>
  );
}

export function ArrowRightIcon({ className = 'h-4 w-4' }) {
  return (
    <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 10h11M11.5 6l4 4-4 4" />
    </svg>
  );
}
