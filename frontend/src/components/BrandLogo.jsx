export function BarberIcon({ className = "h-6 w-6" }) {
  return (
    <svg
      viewBox="0 0 40 40"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
    >
      {/* Classic Barber Shield / Crest */}
      <rect
        x="2"
        y="2"
        width="36"
        height="36"
        rx="10"
        fill="#0A0A0A"
        stroke="#D4AF37"
        strokeWidth="2"
      />
      {/* Diagonal Barber-Pole Accent Stripes (top-right corner) */}
      <path d="M26 4L36 14" stroke="#D4AF37" strokeWidth="1.5" strokeOpacity="0.45" strokeLinecap="round" />
      <path d="M30 4L36 10" stroke="#D4AF37" strokeWidth="1.5" strokeOpacity="0.3" strokeLinecap="round" />

      {/* Barber Shears / Scissors */}
      <circle cx="13" cy="27.5" r="3.2" stroke="#D4AF37" strokeWidth="2" />
      <circle cx="27" cy="27.5" r="3.2" stroke="#D4AF37" strokeWidth="2" />
      <path
        d="M15.2 25.1L25.8 10.5"
        stroke="#D4AF37"
        strokeWidth="2.2"
        strokeLinecap="round"
      />
      <path
        d="M24.8 25.1L14.2 10.5"
        stroke="#E6C766"
        strokeWidth="2.2"
        strokeLinecap="round"
      />
      {/* Pivot Screw */}
      <circle cx="20" cy="18.5" r="1.4" fill="#F8F7F4" />

      {/* Barber Comb Teeth Silhouette at Top */}
      <path
        d="M16 7.5H24"
        stroke="#D4AF37"
        strokeWidth="1.6"
        strokeLinecap="round"
      />
      <path
        d="M17.5 7.5V10M20 7.5V10M22.5 7.5V10"
        stroke="#D4AF37"
        strokeWidth="1.3"
        strokeLinecap="round"
      />
    </svg>
  );
}

export default function BrandLogo({ showTagline = true }) {
  return (
    <div className="flex items-center gap-3">
      <BarberIcon className="h-10 w-10 shrink-0 transition-transform duration-200 hover:scale-105" />
      <div className="leading-none">
        <span className="font-display text-lg font-semibold tracking-wider text-white">
          TRIM<span className="text-gold">ORA</span>
        </span>
        {showTagline && (
          <p className="mt-1 font-sans text-[10px] font-normal tracking-wide text-neutral-400">
            Find your style. Own your look.
          </p>
        )}
      </div>
    </div>
  );
}
