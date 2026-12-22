import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Página não encontrada",
  robots: { index: false },
};

/** O símbolo com "deslocamento de camada", a falha clássica de impressão 3D. */
const SLICES = [
  [0, 18, 0],
  [18, 34, 14],
  [34, 47, 14],
  [47, 63, -10],
  [63, 80, 22],
  [80, 100, 22],
];

export default function NotFound() {
  return (
    <section className="stage-light flex min-h-[100svh] items-center bg-wine-900 pt-24 pb-16">
      <div className="wrap grid items-center gap-12 lg:grid-cols-12">
        <div aria-hidden className="relative mx-auto aspect-[1/1.08] w-64 sm:w-80 lg:col-span-5 lg:w-full lg:max-w-md">
          {SLICES.map(([top, bottom, dx]) => (
            <span
              key={top}
              className="absolute inset-0 bg-[url(/brand/alto-relevo-simbolo-cor-sobre-vinho.svg)] bg-contain bg-center bg-no-repeat"
              style={{ clipPath: `inset(${top}% 0 ${100 - bottom}% 0)`, transform: `translateX(${dx}px)` }}
            />
          ))}
        </div>
        <div className="lg:col-span-7">
          <p className="text-lg font-bold text-gold-400">Erro 404</p>
          <h1 className="text-title mt-3 font-extrabold">Essa camada saiu do lugar.</h1>
          <p className="text-lede mt-6 max-w-[34rem] text-cream-300">
            A página que você procurou não existe ou mudou de endereço. O catálogo e a página inicial continuam no lugar.
          </p>
          <div className="mt-9 flex flex-wrap gap-3">
            <Link href="/" className="btn btn-gold">
              Ir para o início
            </Link>
            <Link href="/catalogo/" className="btn btn-line">
              Ver o catálogo
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
}
