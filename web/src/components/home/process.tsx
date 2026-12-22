"use client";

import { useEffect, useRef, useState } from "react";
import { useMediaQuery } from "@/lib/use-media-query";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { steps } from "@/content/home";
import { ProcessSlot, useSceneSupport } from "@/components/three/scene-slot";

/** Seção fixada: o scroll conduz o vaso pelas cinco etapas. */
export function Process() {
  const section = useRef<HTMLElement>(null);
  const progress = useRef(0);
  const [active, setActive] = useState(0);
  const prefersReduced = useMediaQuery("(prefers-reduced-motion: reduce)");
  const support = useSceneSupport();
  const noScene = support.ready && !support.webgl;
  // sem movimento ou sem cena 3D, a seção vira uma lista comum, sem fixar no scroll
  const reduced = prefersReduced || noScene;

  useEffect(() => {
    if (reduced || !section.current) {
      progress.current = 1;
      return;
    }
    gsap.registerPlugin(ScrollTrigger);
    const st = ScrollTrigger.create({
      trigger: section.current,
      start: "top top",
      end: "bottom bottom",
      onUpdate: (self) => {
        progress.current = self.progress;
        setActive(Math.min(steps.length - 1, Math.floor(self.progress * steps.length)));
      },
    });
    return () => st.kill();
  }, [reduced]);

  return (
    <section
      id="processo"
      ref={section}
      aria-labelledby="processo-title"
      className={`relative scroll-mt-0 ${reduced ? "" : "h-[460svh]"}`}
    >
      <div className={`${reduced ? "" : "sticky top-0 h-[100svh]"} overflow-hidden`}>
        <div
          className={`wrap grid h-full gap-4 pt-20 pb-8 lg:items-center lg:gap-10 lg:pt-20 ${
            noScene ? "lg:pb-28" : "grid-rows-[38svh_1fr] lg:grid-cols-12 lg:grid-rows-1"
          }`}
        >
          <div className={noScene ? "" : "row-start-2 lg:col-span-5 lg:row-start-1"}>
            <h2 id="processo-title" className="text-[2rem] leading-none font-bold tracking-tight lg:text-title">
              Como a sua peça nasce
            </h2>
            <ol
              className={
                noScene
                  ? "mt-8 grid gap-x-8 gap-y-2 sm:grid-cols-2 lg:mt-12 lg:grid-cols-5"
                  : "mt-5 space-y-0.5 lg:mt-10 lg:space-y-1"
              }
            >
              {steps.map((s, i) => {
                const on = reduced || i === active;
                return (
                  <li key={s.title} aria-current={!reduced && i === active ? "step" : undefined}>
                    <div className={`flex items-baseline gap-4 transition-colors duration-500 ${on ? "text-cream-100" : "text-cream-300/45"}`}>
                      <span className="w-6 shrink-0 text-sm font-bold tabular-nums text-gold-400">{i + 1}</span>
                      <h3 className="text-xl font-bold sm:text-2xl">{s.title}</h3>
                    </div>
                    <div
                      className={`grid pl-10 transition-[grid-template-rows,opacity] duration-500 ease-[var(--ease-print)] ${
                        on ? "grid-rows-[1fr] opacity-100" : "grid-rows-[0fr] opacity-0"
                      }`}
                    >
                      <p className="overflow-hidden pb-3 pt-1.5 text-cream-300 max-lg:text-[0.95rem]">{s.body}</p>
                    </div>
                  </li>
                );
              })}
            </ol>
          </div>
          {!noScene && (
            <div className={`row-start-1 min-h-0 lg:col-span-7 lg:h-[78svh] ${reduced ? "h-[60svh]" : ""}`}>
              <ProcessSlot progress={progress} fallback={null} />
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
