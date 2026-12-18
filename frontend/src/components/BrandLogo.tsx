export function BrandLogo({ dark = true }: { dark?: boolean }) {
  return (
    <div className="flex items-center gap-2.5 select-none">
      <svg width="28" height="28" viewBox="0 0 28 28" fill="none" aria-hidden="true">
        <rect width="28" height="28" rx="6" fill={dark ? '#181E24' : '#101418'} stroke="#159A78" strokeWidth="1.25" />
        <path d="M7.5 19.5V8.5L14 15.5L20.5 8.5V19.5" stroke="#159A78" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        <circle cx="14" cy="19.5" r="1.5" fill="#E2E6E9" />
      </svg>
      <div className="flex flex-col leading-none">
        <span className={`text-sm font-semibold tracking-tight ${dark ? 'text-white' : 'text-[#18212B]'}`}>
          NEGOTIA <span className="text-[#159A78]">AI</span>
        </span>
        <span className={`text-[10px] tracking-wide ${dark ? 'text-slate-400' : 'text-[#68737D]'}`}>
          PROCUREMENT MEMORY
        </span>
      </div>
    </div>
  );
}
