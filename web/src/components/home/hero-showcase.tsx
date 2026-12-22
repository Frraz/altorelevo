"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { showcase } from "@/content/home";
import giro from "@/content/giro.json";
import { quoteMessage, whatsappLink } from "@/content/site";
import { Turntable, type FrameSet } from "@/components/turntable";
import { fotoSrc, fotoSrcSet } from "@/lib/imagens";

const quadros = giro as Record<string, FrameSet>;

/** Prefere movimento reduzido? (lido só no cliente) */
function useReducedMotion() {
  const [reduzido, setReduzido] = useState(false);
  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setReduzido(mq.matches);
    update();
    mq.addEventListener("change", update);
    return () => mq.removeEventListener("change", update);
  }, []);
  return reduzido;
}

/**
 * Vitrine do topo: cada peça é impressa e depois gira (fotos do Blender). Arrastar gira à
 * mão; o botão pausa o giro e a troca de peça. A etiqueta e os botões acompanham a peça.
 */
export function HeroShowcase() {
  const [index, setIndex] = useState(0);
  const [pausado, setPausado] = useState(false);
  const reduzido = useReducedMotion();
  const parado = pausado || reduzido;
  const piece = showcase[index];
  const frames = quadros[piece.slug];

  const proxima = useCallback(() => {
    if (!parado) setIndex((i) => (i + 1) % showcase.length);
  }, [parado]);

  // sem sequência de giro (ainda não renderizada), troca pela foto a cada 7 s
  useEffect(() => {
    if (frames || parado) return;
    const id = setTimeout(proxima, 7000);
    return () => clearTimeout(id);
  }, [frames, parado, proxima, index]);

  return (
    <div className="flex h-full flex-col">
      <div className="relative min-h-0 flex-1">
        {frames ? (
          <Turntable
            key={piece.slug}
            slug={piece.slug}
            frames={frames}
            label={`${piece.name}: arraste para girar`}
            paused={parado}
            still={reduzido}
            onVolta={proxima}
          />
        ) : (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            key={piece.slug}
            src={fotoSrc(piece.slug)}
            srcSet={fotoSrcSet(piece.slug)}
            sizes="(min-width: 1024px) 45vw, 92vw"
            alt={piece.name}
            className="mx-auto h-full w-auto max-w-full rounded-[10px] object-contain motion-safe:animate-[rise_.5s_var(--ease-print)_both]"
          />
        )}
      </div>

      <div className="relative z-10 mt-3">
        <div aria-live="polite" className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1">
          <p>
            <span className="block text-[1.05rem] font-semibold text-cream-50">{piece.name}</span>
            <span className="block text-[0.95rem] text-cream-300">{piece.note}</span>
          </p>
          <p className="flex gap-5 text-[0.95rem] font-semibold">
            <a href={whatsappLink(quoteMessage(piece.name))} target="_blank" rel="noopener" className="link-underline text-gold-300">
              Quero um assim
            </a>
            <Link href={`/catalogo/#${piece.slug}`} className="link-underline text-cream-200">
              Detalhes
            </Link>
          </p>
        </div>

        <div className="mt-4 flex items-end gap-3">
          <button
            type="button"
            onClick={() => setPausado((p) => !p)}
            aria-pressed={pausado}
            aria-label={pausado ? "Continuar a vitrine" : "Pausar a vitrine"}
            className="grid size-10 shrink-0 place-items-center rounded-full border border-cream-300/30 text-cream-100 transition-colors hover:bg-cream-100 hover:text-wine-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-gold-400"
          >
            {pausado ? (
              <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
                <path d="M3 1.5v11l9-5.5z" fill="currentColor" />
              </svg>
            ) : (
              <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
                <path d="M3 1.5h3v11H3zM8 1.5h3v11H8z" fill="currentColor" />
              </svg>
            )}
          </button>
          <ul className="grid flex-1 grid-cols-5 gap-1.5" aria-label="Peças da vitrine">
            {showcase.map((s, i) => (
              <li key={s.slug}>
                <button
                  type="button"
                  aria-pressed={i === index}
                  onClick={() => setIndex(i)}
                  className="block w-full pt-2.5 text-left text-[0.8rem] leading-tight text-cream-300 transition-colors hover:text-cream-50 aria-pressed:text-cream-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-gold-400"
                >
                  <span aria-hidden className={`mb-2 block h-[3px] rounded-full ${i === index ? "bg-gold-400" : "bg-wine-700"}`} />
                  <span className="hidden sm:inline">{s.name}</span>
                  <span className="sr-only sm:hidden">{s.name}</span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
