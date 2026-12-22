"use client";

import { useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";

/** Abas acessíveis (setas do teclado, roving tabindex); os painéis vêm prontos do servidor. */
export function Tabs({ label, tabs, panels }: { label: string; tabs: string[]; panels: ReactNode[] }) {
  const [active, setActive] = useState(0);
  const id = useId();
  const refs = useRef<(HTMLButtonElement | null)[]>([]);

  const onKey = (e: KeyboardEvent) => {
    const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (!d && e.key !== "Home" && e.key !== "End") return;
    e.preventDefault();
    const n = e.key === "Home" ? 0 : e.key === "End" ? tabs.length - 1 : (active + d + tabs.length) % tabs.length;
    setActive(n);
    refs.current[n]?.focus();
  };

  return (
    <div>
      <div className="wrap">
        <div role="tablist" aria-label={label} onKeyDown={onKey} className="-mx-1 flex gap-2 overflow-x-auto px-1 pb-1 [scrollbar-width:none]">
          {tabs.map((t, i) => (
            <button
              key={t}
              ref={(el) => {
                refs.current[i] = el;
              }}
              role="tab"
              id={`${id}-t${i}`}
              aria-selected={i === active}
              aria-controls={`${id}-p${i}`}
              tabIndex={i === active ? 0 : -1}
              onClick={() => setActive(i)}
              className="shrink-0 rounded-full border border-ink/15 px-4 py-2 text-[0.95rem] font-semibold whitespace-nowrap text-ink/75 transition-colors hover:border-ink/40 hover:text-ink aria-selected:border-wine-900 aria-selected:bg-wine-900 aria-selected:text-cream-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-wine-700"
            >
              {t}
            </button>
          ))}
        </div>
      </div>
      {panels.map((p, i) => (
        <div key={i} role="tabpanel" id={`${id}-p${i}`} aria-labelledby={`${id}-t${i}`} hidden={i !== active} className="mt-10">
          {p}
        </div>
      ))}
    </div>
  );
}
