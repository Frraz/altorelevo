import Link from "next/link";
import { Rail } from "@/components/rail";
import { Tabs } from "@/components/tabs";
import { catalog, type CatalogItem } from "@/content/catalog";
import { business, custom, faq, finalCta, occasions, solutions, specs } from "@/content/home";
import { quoteMessage, whatsappLink } from "@/content/site";
import { CatalogImage, PieceImage } from "@/components/catalog-image";
import { LogoTilt } from "@/components/home/logo-tilt";

const bySlug = (slug: string) => catalog.find((c) => c.slug === slug) as CatalogItem;

export function Specs() {
  return (
    <section aria-label="O que a máquina faz" className="border-y border-wine-700/50 bg-wine-950">
      <dl className="wrap grid gap-x-10 gap-y-8 py-12 sm:grid-cols-2 lg:grid-cols-4 lg:py-14">
        {specs.map((s) => (
          <div key={s.value}>
            <dt className="text-2xl font-extrabold tracking-tight text-gold-400 tabular-nums">{s.value}</dt>
            <dd className="mt-1.5 max-w-[28ch] text-[0.95rem] leading-snug text-cream-300">{s.label}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

/** Situações reais, cada uma com a peça que resolve. */
export function Solutions() {
  return (
    <section aria-labelledby="resolve-title" className="wrap py-24 md:py-32">
      <div className="max-w-[46rem]">
        <h2 id="resolve-title" className="text-title font-bold">
          {solutions.title}
        </h2>
        <p className="text-lede mt-5 text-cream-300">{solutions.lede}</p>
      </div>
      <ul className="mt-14 grid gap-x-8 gap-y-14 sm:grid-cols-2 lg:grid-cols-3">
        {solutions.items.map((s) => {
          const item = bySlug(s.slug);
          return (
            <li key={s.slug}>
              <Link href={`/catalogo/#${s.slug}`} className="group block">
                <div className="overflow-hidden rounded-[10px]">
                  <CatalogImage
                    item={item}
                    sizes="(min-width: 1024px) 30vw, (min-width: 640px) 45vw, 90vw"
                    className="transition-transform duration-700 ease-[var(--ease-print)] group-hover:scale-[1.03]"
                  />
                </div>
                <h3 className="mt-5 text-xl font-bold text-cream-50">{s.title}</h3>
                <p className="mt-2 max-w-[42ch] text-cream-300">{s.body}</p>
              </Link>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

function Card({ item }: { item: CatalogItem }) {
  return (
    <li className="w-[72vw] max-w-[300px] shrink-0 snap-start">
      <Link href={`/catalogo/#${item.slug}`} className="group block">
        <div className="overflow-hidden rounded-[10px]">
          <CatalogImage item={item} sizes="300px" className="transition-transform duration-700 ease-[var(--ease-print)] group-hover:scale-[1.03]" />
        </div>
        <h3 className="mt-4 text-lg font-bold">{item.name}</h3>
        <p className="mt-1 text-[0.95rem] leading-snug text-ink/70">{item.summary}</p>
      </Link>
    </li>
  );
}

/** Ideias agrupadas por ocasião, em abas com trilho de peças. */
export function Occasions() {
  return (
    <section aria-labelledby="ocasiao-title" className="on-cream bg-cream-100 py-24 text-ink md:py-32">
      <div className="wrap flex flex-col justify-between gap-6 md:flex-row md:items-end">
        <div>
          <h2 id="ocasiao-title" className="text-title font-bold">
            {occasions.title}
          </h2>
          <p className="text-lede mt-5 max-w-[36rem] text-ink/75">{occasions.lede}</p>
        </div>
        <Link href="/catalogo/" className="btn btn-wine shrink-0 self-start md:self-auto">
          Ver as 28 ideias do catálogo
        </Link>
      </div>
      <div className="mt-12">
        <Tabs
          label="Ocasiões"
          tabs={occasions.tabs.map((t) => t.label)}
          panels={occasions.tabs.map((t) => (
            <Rail key={t.id} label={`Ideias para ${t.label}`}>
              {t.slugs.map((s) => (
                <Card key={s} item={bySlug(s)} />
              ))}
            </Rail>
          ))}
        />
      </div>
    </section>
  );
}

export function Custom() {
  return (
    <section aria-labelledby="sob-medida-title" className="wrap py-24 md:py-32">
      <div className="max-w-[44rem]">
        <h2 id="sob-medida-title" className="text-title font-bold">
          {custom.title}
        </h2>
        <p className="text-lede mt-5 text-cream-300">{custom.lede}</p>
      </div>
      <ol className="mt-14 grid gap-8 md:grid-cols-3">
        {custom.items.map((it) => (
          <li key={it.title} className="grid grid-cols-[7rem_1fr] items-start gap-5 md:block">
            <div className="overflow-hidden rounded-[10px]">
              <PieceImage slug={it.slug} alt="" sizes="(min-width: 768px) 30vw, 7rem" className="aspect-[4/5] w-full object-cover md:aspect-[5/4]" />
            </div>
            <div>
              <h3 className="text-xl font-bold text-gold-400 md:mt-5">{it.title}</h3>
              <p className="mt-2 max-w-[36ch] text-cream-300">{it.body}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  );
}

export function Business() {
  return (
    <section aria-labelledby="empresas-title" className="bg-wine-800">
      <div className="wrap grid items-center gap-10 py-20 md:py-24 lg:grid-cols-12">
        <div className="aspect-square w-full max-w-[34rem] justify-self-center lg:col-span-6">
          <LogoTilt
            fallback={<PieceImage slug="logo-placa" alt="Placa com o logo da Alto Relevo impresso em relevo, em quatro cores" sizes="34rem" className="h-full w-full rounded-[10px] object-cover" />}
          />
        </div>
        <div className="lg:col-span-6">
          <h2 id="empresas-title" className="text-title font-bold">
            {business.title}
          </h2>
          <p className="text-lede mt-6 max-w-[36rem] text-cream-300">{business.body}</p>
          <Link href="/empresas/" className="btn btn-gold mt-8">
            {business.cta}
          </Link>
        </div>
      </div>
    </section>
  );
}

export function Faq() {
  return (
    <section id="perguntas" aria-labelledby="faq-title" className="wrap scroll-mt-24 py-24 md:py-32">
      <div className="grid gap-10 lg:grid-cols-12">
        <h2 id="faq-title" className="text-title font-bold lg:col-span-4">
          Perguntas frequentes
        </h2>
        <div className="divide-y divide-wine-700/70 border-y border-wine-700/70 lg:col-span-8">
          {faq.map((f) => (
            <details key={f.q} className="group">
              <summary className="flex cursor-pointer list-none items-center justify-between gap-6 py-6 text-lg font-semibold [&::-webkit-details-marker]:hidden">
                {f.q}
                <span
                  aria-hidden
                  className="relative h-4 w-4 shrink-0 before:absolute before:left-0 before:top-1/2 before:h-0.5 before:w-4 before:-translate-y-1/2 before:bg-gold-400 after:absolute after:left-1/2 after:top-0 after:h-4 after:w-0.5 after:-translate-x-1/2 after:bg-gold-400 after:transition-transform after:duration-300 group-open:after:scale-y-0"
                />
              </summary>
              <p className="max-w-[60ch] pb-7 text-cream-300">{f.a}</p>
            </details>
          ))}
        </div>
      </div>
    </section>
  );
}

export function FinalCta() {
  return (
    <section aria-labelledby="cta-title" className="on-cream bg-gold-400 text-wine-950">
      <div className="wrap flex flex-col items-center py-24 text-center md:py-28">
        <h2 id="cta-title" className="text-title max-w-[18ch] font-extrabold text-balance">
          {finalCta.title}
        </h2>
        <p className="text-lede mt-5 max-w-[34rem] text-wine-900/80">{finalCta.body}</p>
        <a href={whatsappLink(quoteMessage())} target="_blank" rel="noopener" className="btn btn-wine mt-9">
          {finalCta.cta}
        </a>
      </div>
    </section>
  );
}
