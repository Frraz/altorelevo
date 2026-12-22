import Link from "next/link";
import { categories } from "@/content/catalog";
import { machine, nav, quoteMessage, site, whatsappLink } from "@/content/site";

export function SiteFooter() {
  const year = new Date().getFullYear();
  return (
    <footer className="border-t border-wine-700/50 bg-wine-950">
      <div className="wrap grid gap-12 py-16 md:grid-cols-12 md:py-20">
        <div className="md:col-span-5">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src="/brand/alto-relevo-vertical-cor-sobre-vinho.svg" alt="Alto Relevo, modelagem e impressão 3D" width={220} height={200} className="h-auto w-52" />
          <p className="mt-6 max-w-sm text-cream-300">
            Impressão em {machine.name}: até {machine.maxColors} cores na mesma peça, {machine.buildVolumeCm} por peça.
          </p>
        </div>

        <nav aria-label="Rodapé" className="md:col-span-3">
          <h2 className="text-sm font-bold text-gold-400">Site</h2>
          <ul className="mt-4 space-y-2.5">
            <li><Link href="/" className="text-cream-300 hover:text-cream-100">Início</Link></li>
            {nav.map((n) => (
              <li key={n.href}>
                <Link href={n.href} className="text-cream-300 hover:text-cream-100">{n.label}</Link>
              </li>
            ))}
          </ul>
        </nav>

        <div className="md:col-span-4">
          <h2 className="text-sm font-bold text-gold-400">Catálogo</h2>
          <ul className="mt-4 space-y-2.5">
            {categories.map((c) => (
              <li key={c.id}>
                <Link href={`/catalogo/?categoria=${c.id}`} className="text-cream-300 hover:text-cream-100">{c.name}</Link>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="wrap flex flex-col gap-4 border-t border-wine-700/50 py-8 text-sm text-cream-300 md:flex-row md:items-center md:justify-between">
        <p>© {year} {site.name}. {site.city} ({site.region}), envio para {site.serviceArea}.</p>
        <ul className="flex flex-wrap gap-x-6 gap-y-2">
          <li><a href={whatsappLink(quoteMessage())} target="_blank" rel="noopener" className="hover:text-cream-100">WhatsApp</a></li>
          <li><a href={`https://instagram.com/${site.instagram}`} target="_blank" rel="noopener" className="hover:text-cream-100">Instagram</a></li>
          <li><a href={`mailto:${site.email}`} className="hover:text-cream-100">{site.email}</a></li>
        </ul>
      </div>
    </footer>
  );
}
