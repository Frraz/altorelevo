"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { CatalogItem, CategoryId } from "@/content/catalog";
import { categories } from "@/content/catalog";
import { quoteMessage, whatsappLink } from "@/content/site";
import { FOTO_H, FOTO_W, fotoSrc, fotoSrcSet } from "@/lib/imagens";

const norm = (s: string) => s.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();

function Img({ item, hasImage, eager = false }: { item: CatalogItem; hasImage: boolean; eager?: boolean }) {
  if (!hasImage) {
    return (
      <div className="flex aspect-[4/5] items-end bg-wine-800 p-5" role="img" aria-label={`${item.name} (imagem em breve)`}>
        <span className="max-w-[12ch] text-2xl font-extrabold leading-tight tracking-tight text-gold-400/80">{item.name}</span>
      </div>
    );
  }
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={fotoSrc(item.slug)}
      srcSet={fotoSrcSet(item.slug)}
      sizes="(min-width: 1024px) 24vw, (min-width: 640px) 45vw, 90vw"
      alt={item.name}
      width={FOTO_W}
      height={FOTO_H}
      loading={eager ? "eager" : "lazy"}
      decoding="async"
      className="aspect-[4/5] w-full object-cover"
    />
  );
}

export function CatalogBrowser({ items, images }: { items: CatalogItem[]; images: Record<string, boolean> }) {
  const [cat, setCat] = useState<CategoryId | "todas">("todas");
  const [q, setQ] = useState("");
  const [open, setOpen] = useState<CatalogItem | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);

  // estado inicial pela URL (?categoria=… e #item). Só existe no navegador: o HTML
  // estático sai com "todas" e o efeito sincroniza depois da hidratação.
  useEffect(() => {
    /* eslint-disable react-hooks/set-state-in-effect */
    const params = new URLSearchParams(window.location.search);
    const c = params.get("categoria") as CategoryId | null;
    if (c && categories.some((x) => x.id === c)) setCat(c);
    const hash = decodeURIComponent(window.location.hash.slice(1));
    const it = items.find((i) => i.slug === hash);
    if (it) setOpen(it);
    /* eslint-enable react-hooks/set-state-in-effect */
  }, [items]);

  // mantém a URL compartilhável
  useEffect(() => {
    const url = new URL(window.location.href);
    if (cat === "todas") url.searchParams.delete("categoria");
    else url.searchParams.set("categoria", cat);
    url.hash = open ? open.slug : "";
    window.history.replaceState(null, "", url);
  }, [cat, open]);

  useEffect(() => {
    const d = dialog.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);

  const close = useCallback(() => setOpen(null), []);

  const visible = useMemo(() => {
    const nq = norm(q.trim());
    return items.filter(
      (i) =>
        (cat === "todas" || i.category === cat) &&
        (!nq || norm(`${i.name} ${i.summary} ${i.materials.join(" ")}`).includes(nq)),
    );
  }, [items, cat, q]);

  const count = (id: CategoryId | "todas") => (id === "todas" ? items.length : items.filter((i) => i.category === id).length);

  return (
    <>
      <div className="sticky top-[4.5rem] z-30 border-b border-wine-700/50 bg-wine-900/95 backdrop-blur-md">
        <div className="wrap flex flex-col gap-4 py-4 lg:flex-row lg:items-center lg:justify-between">
          <div role="group" aria-label="Filtrar por categoria" className="-mx-1 flex gap-2 overflow-x-auto px-1 pb-1 [scrollbar-width:none]">
            {([{ id: "todas", name: "Todas" }, ...categories] as { id: CategoryId | "todas"; name: string }[]).map((c) => (
              <button
                key={c.id}
                type="button"
                aria-pressed={cat === c.id}
                onClick={() => setCat(c.id)}
                className={`shrink-0 rounded-md border px-3.5 py-2 text-sm font-semibold transition-colors ${
                  cat === c.id ? "border-gold-400 bg-gold-400 text-wine-950" : "border-wine-700 text-cream-300 hover:border-cream-300/60 hover:text-cream-100"
                }`}
              >
                {c.name} <span className="tabular-nums opacity-70">{count(c.id)}</span>
              </button>
            ))}
          </div>
          <label className="relative block lg:w-72">
            <span className="sr-only">Buscar no catálogo</span>
            <input
              type="search"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Buscar: vaso, chaveiro, PETG…"
              className="h-11 w-full rounded-md border border-wine-700 bg-wine-950/60 px-4 text-[0.95rem] text-cream-100 placeholder:text-cream-300/60 focus:border-gold-400 focus:outline-none"
            />
          </label>
        </div>
      </div>

      <div className="wrap py-12">
        <p className="mb-8 text-sm text-cream-300" aria-live="polite">
          {visible.length === 1 ? "1 ideia" : `${visible.length} ideias`}
          {cat !== "todas" && ` em ${categories.find((c) => c.id === cat)?.name}`}
          {q && ` para “${q}”`}. Fotos: renders dos modelos 3D.
        </p>

        {visible.length === 0 ? (
          <div className="rounded-[10px] border border-wine-700 p-10">
            <p className="text-xl font-bold">Nada com esse nome no catálogo ainda.</p>
            <p className="mt-2 max-w-[48ch] text-cream-300">
              Se dá para modelar, dá para imprimir. Conte a sua ideia e a gente responde com valor e prazo.
            </p>
            <a href={whatsappLink(quoteMessage(q || undefined))} target="_blank" rel="noopener" className="btn btn-gold mt-6">
              Pedir orçamento da minha ideia
            </a>
          </div>
        ) : (
          <ul className="grid gap-x-6 gap-y-12 sm:grid-cols-2 lg:grid-cols-4">
            {visible.map((item, i) => (
              <li key={item.slug} id={item.slug}>
                <button type="button" onClick={() => setOpen(item)} className="group block w-full text-left" aria-haspopup="dialog">
                  <div className="overflow-hidden rounded-[10px]">
                    <div className="transition-transform duration-700 ease-[var(--ease-print)] group-hover:scale-[1.03]">
                      <Img item={item} hasImage={images[item.slug]} eager={i < 4} />
                    </div>
                  </div>
                  <h2 className="mt-4 text-lg font-bold group-hover:text-gold-400">{item.name}</h2>
                  <p className="mt-1 text-[0.95rem] leading-snug text-cream-300">{item.summary}</p>
                  <p className="mt-3 text-sm text-cream-300/80">
                    {item.colors === 1 ? "Uma cor" : `Até ${item.colors} cores`} em {item.materials.join(", ")}
                  </p>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      <dialog
        ref={dialog}
        onClose={close}
        onClick={(e) => e.target === dialog.current && close()}
        aria-labelledby="item-title"
        className="m-auto w-[min(960px,calc(100vw-2rem))] max-h-[calc(100svh-2rem)] overflow-auto rounded-[12px] bg-wine-900 p-0 text-cream-100 backdrop:bg-wine-950/80 backdrop:backdrop-blur-sm"
      >
        {open && (
          <div className="grid md:grid-cols-2">
            <div className="md:sticky md:top-0 md:self-start">
              <Img item={open} hasImage={images[open.slug]} eager />
            </div>
            <div className="flex flex-col p-7 sm:p-9">
              <div className="flex items-start justify-between gap-4">
                <p className="text-sm font-semibold text-gold-400">{categories.find((c) => c.id === open.category)?.name}</p>
                <button type="button" onClick={close} className="-mr-2 -mt-2 flex h-10 w-10 shrink-0 items-center justify-center rounded-md text-2xl leading-none hover:bg-wine-800">
                  <span aria-hidden>×</span>
                  <span className="sr-only">Fechar</span>
                </button>
              </div>
              <h2 id="item-title" className="mt-2 text-3xl font-extrabold tracking-tight">
                {open.name}
              </h2>
              <p className="mt-4 text-cream-300">{open.summary}</p>
              <h3 className="mt-7 font-bold">Como pedir</h3>
              <p className="mt-1.5 text-cream-300">{open.how}</p>
              <dl className="mt-7 grid grid-cols-2 gap-x-6 gap-y-4 border-t border-wine-700 pt-6 text-[0.95rem]">
                <div>
                  <dt className="text-cream-300">Materiais</dt>
                  <dd className="font-semibold">{open.materials.join(", ")}</dd>
                </div>
                <div>
                  <dt className="text-cream-300">Cores</dt>
                  <dd className="font-semibold">até {open.colors}</dd>
                </div>
                <div className="col-span-2">
                  <dt className="text-cream-300">Tamanho típico</dt>
                  <dd className="font-semibold">{open.size}</dd>
                </div>
              </dl>
              <a href={whatsappLink(quoteMessage(open.name))} target="_blank" rel="noopener" className="btn btn-gold mt-8 justify-center">
                Quero um assim
              </a>
              <p className="mt-3 text-sm text-cream-300/80">Abre o WhatsApp com a mensagem pronta.</p>
            </div>
          </div>
        )}
      </dialog>
    </>
  );
}
