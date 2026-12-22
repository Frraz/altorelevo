import type { Metadata } from "next";
import Link from "next/link";
import { byCategory } from "@/content/catalog";
import { machine, whatsappLink } from "@/content/site";
import { CatalogImage, PieceImage } from "@/components/catalog-image";

export const metadata: Metadata = {
  title: "Impressão 3D para empresas: brindes, displays, protótipos e maquetes",
  description:
    "Brindes com a sua marca em relevo, displays de balcão, placas, protótipos e maquetes em impressão 3D. Amostra para aprovar antes do lote.",
  alternates: { canonical: "/empresas/" },
  openGraph: {
    url: "/empresas/",
    title: "Impressão 3D para empresas | Alto Relevo",
    images: [{ url: "/og/og-empresas.png", width: 1200, height: 630 }],
  },
};

const BIZ_MSG = "Olá! Sou de uma empresa e quero um orçamento de impressão 3D.";

const flow = [
  { title: "Briefing", body: "Você manda o que precisa, a quantidade, o logo em vetor e a data. Se tiver arquivo 3D, melhor ainda." },
  { title: "Amostra", body: "Imprimimos uma peça para você ver cor, acabamento e encaixe na mão antes de fechar o lote." },
  { title: "Lote", body: "Com a amostra aprovada, o lote entra na fila com o prazo combinado no orçamento." },
  { title: "Entrega", body: "As peças vão conferidas e embaladas. Retirada em Rondon do Pará ou envio para qualquer cidade do Brasil." },
];

const files = [
  { name: "Logo", body: "SVG, PDF ou AI (vetor). Com ele, o relevo sai nítido em qualquer tamanho." },
  { name: "Modelos 3D", body: "STEP, STL, 3MF ou OBJ. STEP é o melhor para protótipos com medidas exatas." },
  { name: "Sem arquivo", body: "Foto, desenho com medidas ou referência. A modelagem entra no orçamento." },
];

export default function EmpresasPage() {
  const items = byCategory("empresas");
  return (
    <>
      <section className="stage-light bg-wine-900 pt-36 pb-20 md:pt-44 md:pb-28">
        <div className="wrap grid gap-10 lg:grid-cols-12 lg:items-center">
          <div className="lg:col-span-7">
          <h1 className="text-title font-extrabold">Sua marca em objetos que ficam na mesa do cliente.</h1>
            <p className="text-lede mt-6 max-w-[36rem] text-cream-300">
              Brindes com logo em relevo, displays de balcão, placas, protótipos e maquetes, em até {machine.maxColors} cores na mesma peça.
            </p>
            <a href={whatsappLink(BIZ_MSG)} target="_blank" rel="noopener" className="btn btn-gold mt-8">
              Pedir orçamento para a empresa
            </a>
          </div>
          <div className="lg:col-span-5">
            <PieceImage
              slug="logo-placa"
              alt="Placa com o logo da Alto Relevo impresso em relevo, em quatro cores"
              sizes="(min-width: 1024px) 40vw, 90vw"
              className="aspect-[4/5] w-full rounded-[10px] object-cover"
            />
          </div>
        </div>
      </section>

      <section aria-labelledby="solucoes-title" className="on-cream bg-cream-100 py-24 text-ink md:py-32">
        <div className="wrap">
          <h2 id="solucoes-title" className="text-title font-bold">
            O que fazemos para empresas
          </h2>
          <ul className="mt-14 grid gap-x-6 gap-y-12 sm:grid-cols-2 lg:grid-cols-5">
            {items.map((item) => (
              <li key={item.slug}>
                <Link href={`/catalogo/#${item.slug}`} className="group block">
                  <div className="overflow-hidden rounded-[10px]">
                    <CatalogImage item={item} sizes="(min-width: 1024px) 20vw, (min-width: 640px) 45vw, 90vw" className="transition-transform duration-700 group-hover:scale-[1.03]" />
                  </div>
                  <h3 className="mt-4 text-lg font-bold">{item.name}</h3>
                  <p className="mt-1 text-[0.95rem] leading-snug text-ink/70">{item.summary}</p>
                </Link>
              </li>
            ))}
          </ul>
          <p className="mt-8 text-sm text-ink/70">Fotos: renders dos modelos 3D.</p>
        </div>
      </section>

      <section aria-labelledby="lote-title" className="wrap py-24 md:py-32">
        <div className="grid gap-12 lg:grid-cols-12">
          <div className="lg:col-span-4">
            <h2 id="lote-title" className="text-title font-bold">
              Como funciona um lote
            </h2>
            <p className="mt-6 max-w-[30rem] text-cream-300">Você vê e aprova uma peça de verdade antes de o lote começar.</p>
          </div>
          <ol className="grid gap-px overflow-hidden rounded-[10px] bg-wine-700/60 sm:grid-cols-2 lg:col-span-8">
            {flow.map((s, i) => (
              <li key={s.title} className="bg-wine-900 p-7 sm:p-8">
                <span className="text-sm font-bold tabular-nums text-gold-400">{i + 1}</span>
                <h3 className="mt-2 text-xl font-bold">{s.title}</h3>
                <p className="mt-2 text-cream-300">{s.body}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section aria-labelledby="arquivos-title" className="bg-wine-800">
        <div className="wrap grid gap-10 py-24 md:py-28 lg:grid-cols-12">
          <h2 id="arquivos-title" className="text-title font-bold lg:col-span-4">
            O que mandar
          </h2>
          <dl className="grid gap-8 sm:grid-cols-3 lg:col-span-8">
            {files.map((f) => (
              <div key={f.name}>
                <dt className="text-lg font-bold text-gold-400">{f.name}</dt>
                <dd className="mt-2 text-cream-300">{f.body}</dd>
              </div>
            ))}
          </dl>
        </div>
      </section>

      <section aria-labelledby="empresa-cta" className="on-cream bg-gold-400 text-wine-950">
        <div className="wrap flex flex-col items-center py-24 text-center md:py-28">
          <h2 id="empresa-cta" className="text-title max-w-[16ch] font-extrabold">
            Conte o que a sua empresa precisa.
          </h2>
          <p className="text-lede mt-5 max-w-[34rem] text-wine-900/80">A resposta vem com valor, prazo e a proposta de amostra.</p>
          <a href={whatsappLink(BIZ_MSG)} target="_blank" rel="noopener" className="btn btn-wine mt-9">
            Conversar no WhatsApp
          </a>
        </div>
      </section>
    </>
  );
}
