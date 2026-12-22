"use client";

import dynamic from "next/dynamic";
import { useEffect, useRef, useState, type ReactNode } from "react";

/** Suporte a WebGL + preferência de movimento, lidos só no cliente. */
export function useSceneSupport() {
  const [state, setState] = useState<{ ready: boolean; webgl: boolean; reduced: boolean }>({
    ready: false,
    webgl: false,
    reduced: false,
  });
  useEffect(() => {
    let webgl = false;
    try {
      const c = document.createElement("canvas");
      webgl = !!(c.getContext("webgl2") || c.getContext("webgl"));
    } catch {
      webgl = false;
    }
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setState({ ready: true, webgl, reduced: mq.matches });
    update();
    mq.addEventListener("change", update);
    return () => mq.removeEventListener("change", update);
  }, []);
  return state;
}

const ProcessScene = dynamic(() => import("./process-scene"), { ssr: false });
const ColorScene = dynamic(() => import("./color-scene"), { ssr: false });

/** Vira true (e fica) quando o elemento chega a menos de uma tela da viewport. */
function useNear(ref: React.RefObject<HTMLElement | null>, eager: boolean) {
  const [near, setNear] = useState(eager);
  useEffect(() => {
    if (near || !ref.current) return;
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) setNear(true);
      },
      { rootMargin: "100% 0px" },
    );
    io.observe(ref.current);
    return () => io.disconnect();
  }, [near, ref]);
  return near;
}

/**
 * Renderiza a cena 3D ou, sem WebGL, o conteúdo estático de reserva.
 * Cenas fora da primeira dobra (eager=false) só baixam o three.js e montam
 * quando se aproximam, para não disputar a thread principal no carregamento.
 */
function Slot({
  fallback,
  eager = false,
  children,
}: {
  fallback: ReactNode;
  eager?: boolean;
  children: (reduced: boolean) => ReactNode;
}) {
  const box = useRef<HTMLDivElement>(null);
  const s = useSceneSupport();
  const near = useNear(box, eager);
  return (
    <div ref={box} className="h-full w-full">
      {s.ready && (s.webgl ? near && children(s.reduced) : fallback)}
    </div>
  );
}

export function ProcessSlot({ progress, fallback }: { progress: React.RefObject<number>; fallback: ReactNode }) {
  return <Slot fallback={fallback}>{(reduced) => <ProcessScene progress={progress} still={reduced} />}</Slot>;
}

export function ColorSlot({ colors, fallback }: { colors: string[]; fallback: ReactNode }) {
  return <Slot fallback={fallback}>{(reduced) => <ColorScene colors={colors} still={reduced} />}</Slot>;
}
