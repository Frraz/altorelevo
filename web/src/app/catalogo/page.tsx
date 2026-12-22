import type { Metadata } from "next";
import { catalog } from "@/content/catalog";
import { site } from "@/content/site";
import { CatalogBrowser } from "@/components/catalog/catalog-browser";
import { hasCatalogImage } from "@/components/catalog-image";
import { JsonLd } from "@/components/json-ld";

export const metadata: Metadata = {
  title: "Catálogo de ideias para imprimir em 3D",
  description:
    "28 ideias de peças em impressão 3D: decoração, presentes personalizados, brindes para empresas, colecionáveis, utilidades e acessibilidade. Até 4 cores na mesma peça.",
  alternates: { canonical: "/catalogo/" },
  openGraph: {
    url: "/catalogo/",
    title: "Catálogo de ideias | Alto Relevo",
    images: [{ url: "/og/og-catalogo.png", width: 1200, height: 630 }],
  },
};

export default function CatalogoPage() {
  const images = Object.fromEntries(catalog.map((i) => [i.slug, hasCatalogImage(i.slug)]));
  return (
    <>
      <JsonLd
        data={{
          "@context": "https://schema.org",
          "@type": "ItemList",
          name: "Catálogo de ideias Alto Relevo",
          itemListElement: catalog.map((i, n) => ({
            "@type": "ListItem",
            position: n + 1,
            name: i.name,
            description: i.summary,
            url: `${site.url}/catalogo/#${i.slug}`,
          })),
        }}
      />
      <section className="stage-light bg-wine-900 pt-36 pb-14 md:pt-44">
        <div className="wrap grid gap-8 lg:grid-cols-12 lg:items-end">
          <h1 className="text-title font-extrabold lg:col-span-7">O que dá para imprimir</h1>
          <p className="text-lede max-w-[34rem] text-cream-300 lg:col-span-5">
            {catalog.length} ideias que cabem na nossa máquina, de presentes a peças de reposição. Quase todas mudam do seu jeito: nome, cor, tamanho
            ou foto.
          </p>
        </div>
      </section>
      <CatalogBrowser items={catalog} images={images} />
    </>
  );
}
