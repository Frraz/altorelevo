"use client";

import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";

/**
 * Trilho horizontal de cards: arrasta com toque/roda/teclado, sem scrollbar nativa,
 * com setas e barra de progresso. O primeiro card alinha com a coluna do conteúdo.
 */
export function Rail({
  label,
  children,
  tone = "light",
}: {
  label: string;
  children: ReactNode;
  tone?: "light" | "dark";
}) {
  const track = useRef<HTMLUListElement>(null);
  const [state, setState] = useState({ progress: 0, ratio: 1, start: true, end: false });

  const measure = useCallback(() => {
    const el = track.current;
    if (!el) return;
    const max = el.scrollWidth - el.clientWidth;
    setState({
      progress: max > 0 ? el.scrollLeft / max : 0,
      ratio: el.scrollWidth > 0 ? el.clientWidth / el.scrollWidth : 1,
      start: el.scrollLeft < 4,
      end: el.scrollLeft > max - 4,
    });
  }, []);

  // Shift + roda (ou roda horizontal) rola o trilho; antes de chegar ao Lenis, que
  // transformaria o gesto em rolagem vertical da página.
  useEffect(() => {
    const el = track.current;
    if (!el) return;
    const onWheel = (e: WheelEvent) => {
      const horizontal = e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY);
      if (!horizontal) return;
      const dx = e.deltaX || e.deltaY;
      const max = el.scrollWidth - el.clientWidth;
      if ((dx < 0 && el.scrollLeft <= 0) || (dx > 0 && el.scrollLeft >= max - 1)) return;
      e.preventDefault();
      e.stopPropagation();
      el.scrollLeft += dx * (e.deltaMode === 1 ? 32 : 1);
    };
    el.addEventListener("wheel", onWheel, { passive: false });

    // arrastar com o mouse (no toque o navegador já faz isso)
    let start: { x: number; left: number } | null = null;
    let moved = false;
    const onDown = (e: PointerEvent) => {
      if (e.pointerType !== "mouse" || e.button !== 0) return;
      start = { x: e.clientX, left: el.scrollLeft };
      moved = false;
    };
    const onMove = (e: PointerEvent) => {
      if (!start) return;
      const dx = e.clientX - start.x;
      if (!moved && Math.abs(dx) > 6) {
        moved = true;
        el.style.scrollSnapType = "none";
        el.style.cursor = "grabbing";
        el.setPointerCapture(e.pointerId);
      }
      if (moved) el.scrollLeft = start.left - dx;
    };
    const onUp = (e: PointerEvent) => {
      if (!start) return;
      start = null;
      if (moved) {
        el.releasePointerCapture?.(e.pointerId);
        el.style.cursor = "";
        // devolve o snap depois do arraste, alinhando no card mais próximo
        requestAnimationFrame(() => (el.style.scrollSnapType = ""));
      }
    };
    // um arraste não deve abrir o link do card
    const onClick = (e: MouseEvent) => {
      if (moved) {
        e.preventDefault();
        e.stopPropagation();
        moved = false;
      }
    };
    const onDragStart = (e: DragEvent) => e.preventDefault();
    el.addEventListener("pointerdown", onDown);
    el.addEventListener("pointermove", onMove);
    el.addEventListener("pointerup", onUp);
    el.addEventListener("pointercancel", onUp);
    el.addEventListener("click", onClick, true);
    el.addEventListener("dragstart", onDragStart);
    return () => {
      el.removeEventListener("wheel", onWheel);
      el.removeEventListener("pointerdown", onDown);
      el.removeEventListener("pointermove", onMove);
      el.removeEventListener("pointerup", onUp);
      el.removeEventListener("pointercancel", onUp);
      el.removeEventListener("click", onClick, true);
      el.removeEventListener("dragstart", onDragStart);
    };
  }, []);

  useEffect(() => {
    const el = track.current;
    if (!el) return;
    const raf = requestAnimationFrame(measure);
    el.addEventListener("scroll", measure, { passive: true });
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => {
      cancelAnimationFrame(raf);
      el.removeEventListener("scroll", measure);
      ro.disconnect();
    };
  }, [measure]);

  const step = (dir: 1 | -1) => {
    const el = track.current;
    if (!el) return;
    const card = el.querySelector("li");
    const w = card ? card.getBoundingClientRect().width + 20 : el.clientWidth * 0.8;
    el.scrollBy({ left: dir * w * Math.max(1, Math.floor(el.clientWidth / w) - 1), behavior: "smooth" });
  };

  const dark = tone === "dark";
  const btn = `grid size-12 place-items-center rounded-full border transition-colors disabled:opacity-30 disabled:pointer-events-none ${
    dark ? "border-cream-300/30 text-cream-100 hover:bg-cream-100 hover:text-wine-900" : "border-ink/20 text-ink hover:bg-ink hover:text-cream-100"
  }`;

  return (
    <div>
      <ul
        ref={track}
        aria-label={label}
        className="rail flex cursor-grab snap-x snap-mandatory gap-5 overflow-x-auto overscroll-x-contain pb-2 select-none"
      >
        {children}
      </ul>
      <div className="wrap mt-8 flex items-center gap-6">
        <div className={`relative h-[3px] flex-1 overflow-hidden rounded-full ${dark ? "bg-cream-100/12" : "bg-ink/10"}`} aria-hidden>
          <div
            className="absolute inset-y-0 rounded-full bg-gold-400 transition-[left] duration-150"
            style={{ width: `${state.ratio * 100}%`, left: `${state.progress * (1 - state.ratio) * 100}%` }}
          />
        </div>
        <div className="flex gap-2">
          <button type="button" className={btn} onClick={() => step(-1)} disabled={state.start} aria-label="Ver anteriores">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden>
              <path d="M15 5l-7 7 7 7" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </button>
          <button type="button" className={btn} onClick={() => step(1)} disabled={state.end} aria-label="Ver próximos">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden>
              <path d="M9 5l7 7-7 7" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}
