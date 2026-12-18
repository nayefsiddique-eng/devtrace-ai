export function BrandLogo({ dark = true }: { dark?: boolean }) {
  return (
    <div className="flex items-center gap-2.5 select-none">
      <svg width="28" height="28" viewBox="0 0 28 28" fill="none" aria-hidden="true">
        <rect width="28" height="28" rx="6" fill={dark ? '#181E24' : '#101418'} stroke="#3B82F6" strokeWidth="1.25" />
        <path d="M8 9V19M8 14H15L19 9.5M15 14L19 18.5" stroke="#3B82F6" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        <circle cx="19" cy="9.5" r="1.6" fill="#159A78" />
        <circle cx="19" cy="18.5" r="1.6" fill="#E2E6E9" />
      </svg>
      <div className="flex flex-col leading-none">
        <span className={`text-sm font-semibold tracking-tight ${dark ? 'text-white' : 'text-[#18212B]'}`}>
          DEVTRACE <span className="text-[#3B82F6]">AI</span>
        </span>
        <span className={`text-[10px] tracking-wide ${dark ? 'text-slate-400' : 'text-[#68737D]'}`}>
          ENGINEERING MEMORY
        </span>
      </div>
    </div>
  );
}
