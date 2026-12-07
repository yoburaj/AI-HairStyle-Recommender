import { useState } from "react";

export default function BeforeAfterSlider({ originalUrl, previewUrl, hairstyleName }) {
  const [splitPercent, setSplitPercent] = useState(50);

  return (
    <div className="space-y-3">
      <div className="relative mx-auto aspect-[3/4] max-h-[460px] w-full max-w-md overflow-hidden rounded-2xl border border-neutral-800 bg-obsidian shadow-xl">
        <img
          src={previewUrl}
          alt={`${hairstyleName} Preview`}
          className="h-full w-full object-cover"
        />
        <div
          className="absolute inset-0 overflow-hidden"
          style={{ clipPath: `inset(0 ${100 - splitPercent}% 0 0)` }}
        >
          <img
            src={originalUrl}
            alt="Original Upload"
            className="h-full w-full object-cover"
          />
        </div>

        {/* Divider line */}
        <div
          className="pointer-events-none absolute inset-y-0 w-0.5 bg-gold shadow-[0_0_8px_rgba(212,175,55,0.9)]"
          style={{ left: `${splitPercent}%` }}
        >
          <div className="absolute left-1/2 top-1/2 flex h-8 w-8 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full border-2 border-gold bg-obsidian text-[10px] font-bold text-gold">
            ↔
          </div>
        </div>

        <span className="absolute left-3 top-3 rounded-full bg-obsidian/80 px-2.5 py-1 text-[11px] font-semibold text-white">
          BEFORE
        </span>
        <span className="absolute right-3 top-3 rounded-full bg-gold px-2.5 py-1 text-[11px] font-semibold text-obsidian">
          AFTER • {hairstyleName}
        </span>
      </div>

      <div className="mx-auto flex max-w-md items-center gap-3">
        <span className="text-xs font-medium text-neutral-500">Original</span>
        <input
          type="range"
          min={0}
          max={100}
          value={splitPercent}
          onChange={(e) => setSplitPercent(Number(e.target.value))}
          className="h-1.5 flex-1 cursor-pointer accent-gold"
        />
        <span className="text-xs font-medium text-gold-dark">AI Preview</span>
      </div>
    </div>
  );
}
