import Link from "next/link";
import { hero } from "@/content/home";
import { quoteMessage, site, whatsappLink } from "@/content/site";
import { HeroShowcase } from "./hero-showcase";

/**
 * No celular a ordem é título, vitrine e depois o texto, para a peça aparecer
 * já na primeira tela; no desktop o texto fica à esquerda e a vitrine à direita.
 */
export function Hero() {
  return (
    <section aria-labelledby="hero-title" className="stage-light relative isolate overflow-hidden bg-wine-900">
      <div className="wrap grid gap-x-10 pb-10 pt-24 lg:min-h-[100svh] lg:grid-cols-12 lg:grid-rows-[1fr_auto_auto_1fr] lg:pb-12 lg:pt-28">
        <h1
          id="hero-title"
          className="text-hero max-w-[17ch] font-extrabold text-balance motion-safe:animate-[rise_.5s_var(--ease-print)_both] lg:col-span-5 lg:row-start-2"
        >
          {hero.title}
        </h1>

        <div className="mt-4 h-[58svh] min-h-[22rem] lg:col-span-7 lg:col-start-6 lg:row-span-4 lg:row-start-1 lg:mt-0 lg:h-[min(82svh,52rem)] lg:self-center">
          <HeroShowcase />
        </div>

        <div className="mt-10 motion-safe:animate-[rise_.5s_var(--ease-print)_both] lg:col-span-5 lg:row-start-3 lg:mt-0">
          <p className="text-lede max-w-[36rem] text-cream-300 lg:mt-6">{hero.lede}</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a href={whatsappLink(quoteMessage())} target="_blank" rel="noopener" className="btn btn-gold">
              {hero.primary}
            </a>
            <Link href="/catalogo/" className="btn btn-line">
              {hero.secondary}
            </Link>
          </div>
          <p className="mt-8 text-[0.95rem] text-cream-300">
            {site.city} ({site.region}). Enviamos para {site.serviceArea}.
          </p>
        </div>
      </div>
    </section>
  );
}
