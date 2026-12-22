"use client";

import { useState } from "react";
import { colorSection, materials } from "@/content/home";
import { ColorSlot } from "@/components/three/scene-slot";
import { FOTO_H, FOTO_W, fotoSrc, fotoSrcSet } from "@/lib/imagens";

/** Combinações de 4 filamentos, como nos 4 carretéis do AMS Lite (da faixa mais baixa do mapa à mais alta). */
const COMBOS = [
  { name: "Natural", colors: ["#1f4f8c", "#3f7a35", "#9a6a3a", "#f2efe8"], labels: ["Azul", "Verde", "Terra", "Branco"] },
  { name: "Alto Relevo", colors: ["#4a1424", "#a9762b", "#e2a64b", "#f3e4c8"], labels: ["Vinho", "Dourado escuro", "Dourado", "Creme"] },
  { name: "Oceano", colors: ["#0e3a5a", "#1f7a8c", "#bfe3e0", "#f4f1e8"], labels: ["Azul profundo", "Petróleo", "Água", "Branco"] },
  { name: "Pôr do sol", colors: ["#3a1440", "#c2405a", "#f08a4b", "#ffd27a"], labels: ["Ameixa", "Framboesa", "Laranja", "Amarelo"] },
];

export function Colors() {
  const [combo, setCombo] = useState(0);
  const current = COMBOS[combo];
  return (
    <section aria-labelledby="cores-title" className="bg-ink">
      <div className="wrap grid gap-10 py-20 md:py-28 lg:grid-cols-12 lg:items-center">
        <div className="lg:col-span-6">
          <h2 id="cores-title" className="text-title font-bold">
            {colorSection.title}
          </h2>
          <p className="text-lede mt-5 max-w-[34rem] text-cream-300">{colorSection.body}</p>

          <dl className="mt-8 grid gap-6 sm:grid-cols-2">
            {colorSection.points.map((p) => (
              <div key={p.title}>
                <dt className="font-bold text-cream-100">{p.title}</dt>
                <dd className="mt-1.5 text-[0.95rem] text-cream-300">{p.body}</dd>
              </div>
            ))}
          </dl>

          <fieldset className="mt-8">
            <legend className="text-[0.95rem] font-semibold text-cream-100">{colorSection.hint}</legend>
            <div className="mt-3 flex flex-wrap gap-2">
              {COMBOS.map((c, i) => (
                <label
                  key={c.name}
                  className={`flex cursor-pointer items-center gap-2.5 rounded-md border px-3 py-2 transition-colors has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-gold-400 ${
                    i === combo ? "border-gold-400 bg-wine-800" : "border-wine-700 hover:border-cream-300/60"
                  }`}
                >
                  <input type="radio" name="combo" className="sr-only" checked={i === combo} onChange={() => setCombo(i)} />
                  <span aria-hidden className="flex">
                    {c.colors.map((col) => (
                      <span key={col} className="-ml-1 h-4 w-4 rounded-full border-2 border-ink first:ml-0" style={{ background: col }} />
                    ))}
                  </span>
                  <span className="text-sm font-semibold">{c.name}</span>
                </label>
              ))}
            </div>
            <p className="mt-3 text-sm text-cream-300" aria-live="polite">
              Carretéis: {current.labels.join(", ")}.
            </p>
          </fieldset>
        </div>

        <div className="relative h-[46svh] min-h-[320px] max-h-[520px] lg:col-span-6">
          <p className="pointer-events-none absolute bottom-3 left-0 right-0 z-10 text-center text-sm text-cream-300/80">{colorSection.drag}</p>
          <ColorSlot colors={current.colors} fallback={<MapFallback />} />
        </div>
      </div>

      <div className="wrap grid gap-10 pb-20 md:pb-28 lg:grid-cols-12">
        <div className="grid grid-cols-2 gap-3 sm:gap-4 lg:col-span-6">
          {[
            { slug: "miniatura-crua", label: colorSection.cru },
            { slug: "miniatura-pintada", label: colorSection.pintado },
          ].map((f) => (
            <figure key={f.slug}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={fotoSrc(f.slug)}
                srcSet={fotoSrcSet(f.slug)}
                sizes="(min-width: 1024px) 24vw, 46vw"
                alt={f.label}
                width={FOTO_W}
                height={FOTO_H}
                loading="lazy"
                decoding="async"
                className="aspect-[4/5] w-full rounded-[10px] bg-wine-800 object-cover"
              />
              <figcaption className="mt-2.5 text-sm text-cream-300">{f.label}</figcaption>
            </figure>
          ))}
        </div>
        <div className="lg:col-span-6 lg:pl-6">
          <h3 className="text-2xl font-bold">Materiais</h3>
          <dl className="mt-6 divide-y divide-wine-700/60 border-y border-wine-700/60">
            {materials.map((m) => (
              <div key={m.name} className="grid gap-1 py-4 sm:grid-cols-[7rem_1fr] sm:gap-6">
                <dt className="font-bold text-gold-400">{m.name}</dt>
                <dd className="text-[0.95rem] text-cream-300">{m.body}</dd>
              </div>
            ))}
          </dl>
        </div>
      </div>
    </section>
  );
}

/** Sem WebGL: a foto do mapa (nas cores originais). */
function MapFallback() {
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={fotoSrc("mapa-topografico")}
      srcSet={fotoSrcSet("mapa-topografico")}
      sizes="(min-width: 1024px) 45vw, 92vw"
      alt="Mapa topográfico impresso em quatro cores"
      className="mx-auto h-full w-auto max-w-full rounded-[10px] object-contain"
      loading="lazy"
    />
  );
}
