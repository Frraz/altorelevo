"use client";

import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Giro fotográfico: sequência de renders do Blender (models/src/girar.py) desenhada num
 * canvas. Toca a impressão subindo uma vez e depois gira 360°; arrastar gira à mão,
 * com inércia, e as setas do teclado também. No giro cada quadro aparece inteiro (nunca
 * dois misturados, que viravam um "fantasma"): com 144 quadros por volta, 2,5° de um
 * para o outro, o movimento já é contínuo. Só a inclinação da placa mistura quadros.
 */
export type FrameSet = {
  /** larguras disponíveis (px), da maior para a menor */
  larguras: number[];
  /** quadros da impressão subindo (0 = sem animação de impressão) */
  impressao: number;
  /** quadros do giro de 360° (ou da inclinação, no modo "inclinar") */
  giro: number;
  /** altura / largura do quadro */
  proporcao: number;
};

const pad = (n: number) => String(n).padStart(2, "0");
const url = (slug: string, w: number, tipo: "i" | "g", n: number) => `/giro/${slug}/${w}/${tipo}-${pad(n)}.webp`;

/** Carrega uma lista de imagens em ordem de prioridade (um a cada 8 primeiro). */
function useFrames(slug: string, frames: FrameSet, largura: number | null) {
  const imgs = useRef<{ i: (HTMLImageElement | null)[]; g: (HTMLImageElement | null)[] }>({ i: [], g: [] });
  const [pronto, setPronto] = useState(0); // incrementa a cada lote carregado (redesenha)

  useEffect(() => {
    if (!largura) return;
    let vivo = true;
    imgs.current = { i: Array(frames.impressao).fill(null), g: Array(frames.giro).fill(null) };
    const fila: ["i" | "g", number][] = [];
    for (let n = 0; n < frames.impressao; n++) fila.push(["i", n]);
    for (let n = 0; n < frames.giro; n += 8) fila.push(["g", n]);
    for (let n = 4; n < frames.giro; n += 8) fila.push(["g", n]);
    for (let n = 0; n < frames.giro; n++) if (n % 4) fila.push(["g", n]);
    let pos = 0;
    const proximo = async (): Promise<void> => {
      while (vivo && pos < fila.length) {
        const [tipo, n] = fila[pos++];
        const img = new Image();
        img.decoding = "async";
        img.src = url(slug, largura, tipo, n);
        try {
          await img.decode();
        } catch {
          continue;
        }
        if (!vivo) return;
        imgs.current[tipo][n] = img;
        if (pos % 8 === 0 || pos === fila.length) setPronto((p) => p + 1);
      }
    };
    // 3 downloads em paralelo
    void Promise.all([proximo(), proximo(), proximo()]);
    return () => {
      vivo = false;
    };
  }, [slug, frames.impressao, frames.giro, largura]);

  return { imgs, pronto };
}

/** Quadro carregado mais próximo de n (enquanto a sequência ainda baixa). */
function maisProximo(lista: (HTMLImageElement | null)[], n: number) {
  const total = lista.length;
  for (let d = 0; d < total; d++) {
    const a = lista[(n + d) % total];
    if (a) return a;
    const b = lista[(n - d + total) % total];
    if (b) return b;
  }
  return null;
}

export function Turntable({
  slug,
  frames,
  label,
  paused = false,
  still = false,
  modo = "girar",
  onVolta,
  className = "",
}: {
  slug: string;
  frames: FrameSet;
  label: string;
  paused?: boolean;
  /** movimento reduzido: sem impressão nem giro automático */
  still?: boolean;
  /** "girar": 360° contínuo; "inclinar": a sequência segue o ponteiro (placa do logo) */
  modo?: "girar" | "inclinar";
  /** chamado quando a impressão termina e a peça completa uma volta */
  onVolta?: () => void;
  className?: string;
}) {
  const box = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const [largura, setLargura] = useState<number | null>(null);
  const { imgs, pronto } = useFrames(slug, frames, largura);
  const estado = useRef({
    fase: still || frames.impressao === 0 ? "giro" : "impressao",
    t: 0, // progresso da impressão (0..1)
    f: 0, // quadro atual do giro (contínuo)
    vel: 0, // inércia do arraste (quadros/s)
    girado: 0, // quanto já girou desde o fim da impressão (quadros)
    arrastando: false,
    alvo: frames.giro / 2, // modo inclinar: quadro desejado
    avisou: false,
  });
  const pausado = useRef(paused);
  const volta = useRef(onVolta);
  useEffect(() => {
    pausado.current = paused;
    volta.current = onVolta;
  }, [paused, onVolta]);

  // escolhe o conjunto de quadros pela largura real do componente
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const ro = new ResizeObserver(([e]) => {
      const alvo = e.contentRect.width * Math.min(window.devicePixelRatio || 1, 2);
      const opcoes = [...frames.larguras].sort((a, b) => a - b);
      setLargura(opcoes.find((w) => w >= alvo * 0.9) ?? opcoes[opcoes.length - 1]);
      const c = canvas.current;
      if (c) {
        c.width = Math.round(e.contentRect.width * Math.min(window.devicePixelRatio || 1, 2));
        c.height = Math.round(e.contentRect.height * Math.min(window.devicePixelRatio || 1, 2));
      }
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, [frames.larguras]);

  // reinicia ao trocar de peça
  useEffect(() => {
    const s = estado.current;
    s.fase = still || frames.impressao === 0 ? "giro" : "impressao";
    s.t = 0;
    s.f = 0;
    s.vel = 0;
    s.girado = 0;
    s.avisou = false;
  }, [slug, still, frames.impressao]);

  const desenhar = useCallback(() => {
    const c = canvas.current;
    const ctx = c?.getContext("2d");
    if (!c || !ctx) return;
    const s = estado.current;
    ctx.clearRect(0, 0, c.width, c.height);
    // encaixa o quadro (contain) no canvas
    const cabe = (img: HTMLImageElement, alpha: number) => {
      const k = Math.min(c.width / img.naturalWidth, c.height / img.naturalHeight);
      const w = img.naturalWidth * k;
      const h = img.naturalHeight * k;
      ctx.globalAlpha = alpha;
      ctx.drawImage(img, (c.width - w) / 2, (c.height - h) / 2, w, h);
    };
    if (s.fase === "impressao") {
      const n = Math.min(frames.impressao - 1, Math.floor(s.t * frames.impressao));
      const img = imgs.current.i[n] ?? maisProximo(imgs.current.i, n);
      if (img) cabe(img, 1);
    } else if (modo === "girar") {
      const total = frames.giro;
      const n = Math.round(((s.f % total) + total) % total) % total;
      const img = imgs.current.g[n] ?? maisProximo(imgs.current.g, n);
      if (img) cabe(img, 1);
    } else {
      const total = frames.giro;
      const f = ((s.f % total) + total) % total;
      const a = Math.floor(f);
      const b = (a + 1) % total;
      const mix = f - a;
      const ia = imgs.current.g[a] ?? maisProximo(imgs.current.g, a);
      const ib = imgs.current.g[b];
      if (ia) cabe(ia, 1);
      if (ib && mix > 0.02) cabe(ib, mix);
    }
    ctx.globalAlpha = 1;
  }, [frames.impressao, frames.giro, imgs, modo]);

  // laço de animação (só roda enquanto o componente está na tela)
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    let raf = 0;
    let visivel = true;
    let ultimo = performance.now();
    const io = new IntersectionObserver(([e]) => {
      visivel = e.isIntersecting;
      if (visivel) {
        ultimo = performance.now();
        raf = requestAnimationFrame(passo);
      }
    });
    const VOLTA_S = 18; // segundos por volta no giro automático
    const IMPRESSAO_S = 2.6;
    const passo = (agora: number) => {
      const dt = Math.min(0.05, (agora - ultimo) / 1000);
      ultimo = agora;
      const s = estado.current;
      if (s.fase === "impressao") {
        if (!pausado.current) s.t += dt / IMPRESSAO_S;
        if (s.t >= 1) s.fase = "giro";
      } else if (modo === "inclinar") {
        s.f += (s.alvo - s.f) * (1 - Math.exp(-dt * 6));
      } else {
        const auto = still || pausado.current || s.arrastando ? 0 : frames.giro / VOLTA_S;
        if (!s.arrastando) {
          s.vel *= Math.exp(-dt * 3.5);
          if (Math.abs(s.vel) < 0.05) s.vel = 0;
        }
        const d = (auto + (s.arrastando ? 0 : s.vel)) * dt;
        s.f += d;
        s.girado += Math.abs(auto * dt);
        if (!s.avisou && s.girado >= frames.giro) {
          s.avisou = true;
          volta.current?.();
        }
      }
      desenhar();
      if (visivel) raf = requestAnimationFrame(passo);
    };
    io.observe(el);
    return () => {
      cancelAnimationFrame(raf);
      io.disconnect();
    };
  }, [desenhar, frames.giro, modo, still]);

  useEffect(() => {
    desenhar();
  }, [pronto, desenhar]);

  // arraste (mouse, caneta e toque horizontal)
  const arraste = useRef<{ x: number; f: number; t: number; ultX: number } | null>(null);
  const onPointerDown = (e: React.PointerEvent) => {
    if (modo === "inclinar") return;
    const s = estado.current;
    if (s.fase === "impressao") s.fase = "giro";
    s.arrastando = true;
    s.vel = 0;
    arraste.current = { x: e.clientX, f: s.f, t: performance.now(), ultX: e.clientX };
    (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
  };
  const onPointerMove = (e: React.PointerEvent) => {
    const s = estado.current;
    if (modo === "inclinar") {
      const r = box.current?.getBoundingClientRect();
      if (!r) return;
      const x = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
      s.alvo = x * (frames.giro - 1);
      return;
    }
    const a = arraste.current;
    if (!a) return;
    const w = box.current?.clientWidth ?? 600;
    const porPx = frames.giro / (w * 1.4); // atravessar 1,4 larguras = uma volta
    s.f = a.f - (e.clientX - a.x) * porPx;
    const agora = performance.now();
    const dtt = Math.max(1, agora - a.t) / 1000;
    s.vel = (-(e.clientX - a.ultX) * porPx) / dtt;
    a.t = agora;
    a.ultX = e.clientX;
  };
  const onPointerUp = () => {
    estado.current.arrastando = false;
    arraste.current = null;
  };
  const onPointerLeave = () => {
    if (modo === "inclinar") estado.current.alvo = (frames.giro - 1) / 2;
  };
  const onKeyDown = (e: React.KeyboardEvent) => {
    const s = estado.current;
    const passo = modo === "inclinar" ? 2 : frames.giro / 16;
    if (e.key === "ArrowLeft") {
      if (modo === "inclinar") s.alvo = Math.max(0, s.alvo - passo);
      else s.f -= passo;
      e.preventDefault();
    } else if (e.key === "ArrowRight") {
      if (modo === "inclinar") s.alvo = Math.min(frames.giro - 1, s.alvo + passo);
      else s.f += passo;
      e.preventDefault();
    }
    if (s.fase === "impressao") s.fase = "giro";
  };

  return (
    <div
      ref={box}
      role="img"
      aria-label={label}
      tabIndex={0}
      onPointerDown={onPointerDown}
      onPointerMove={onPointerMove}
      onPointerUp={onPointerUp}
      onPointerCancel={onPointerUp}
      onPointerLeave={onPointerLeave}
      onKeyDown={onKeyDown}
      className={`relative h-full w-full touch-pan-y select-none outline-none focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-gold-400 ${
        modo === "girar" ? "cursor-grab active:cursor-grabbing" : ""
      } ${className}`}
    >
      {/* a sombra do render chega fraquinha às bordas do quadro: esmaece antes do limite,
          para nunca aparecer um corte reto sobre o fundo */}
      <canvas
        ref={canvas}
        className="absolute inset-0 h-full w-full"
        style={{
          maskImage:
            "linear-gradient(to bottom, transparent 0, #000 2%, #000 97.5%, transparent 100%), linear-gradient(to right, transparent 0, #000 4%, #000 96%, transparent 100%)",
          maskComposite: "intersect",
          WebkitMaskComposite: "source-in",
          WebkitMaskImage:
            "linear-gradient(to bottom, transparent 0, #000 2%, #000 97.5%, transparent 100%), linear-gradient(to right, transparent 0, #000 4%, #000 96%, transparent 100%)",
        }}
      />
    </div>
  );
}
