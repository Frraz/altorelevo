/**
 * Dados do negócio. Tudo marcado com TODO é provisório e precisa ser
 * preenchido antes de publicar.
 */
export const site = {
  name: "Alto Relevo",
  tagline: "Impressão 3D sob medida em Rondon do Pará",
  description:
    "Modelagem e impressão 3D sob medida em Rondon do Pará (PA), com envio para todo o Brasil: presentes personalizados, decoração, brindes, protótipos e peças de reposição, em até 4 cores na mesma peça.",
  // TODO: confirmar domínio
  url: "https://altorelevo.com.br",
  locale: "pt_BR",
  // TODO: número real (só dígitos, com DDI 55)
  whatsapp: "5500000000000",
  // TODO: @ real
  instagram: "altorelevo",
  // TODO: e-mail real
  email: "contato@altorelevo.com.br",
  city: "Rondon do Pará",
  region: "PA",
  /** Área de atendimento: envio para todo o país. */
  serviceArea: "todo o Brasil",
};

/** Capacidades reais da máquina (Bambu Lab A1 Combo + AMS Lite). */
export const machine = {
  name: "Bambu Lab A1 Combo com AMS Lite",
  buildVolumeCm: "25,6 × 25,6 × 25,6 cm",
  maxColors: 4,
  minLayerMm: "0,08 mm",
  materials: ["PLA", "PLA seda", "PETG", "TPU"],
};

export const whatsappLink = (text: string) =>
  `https://wa.me/${site.whatsapp}?text=${encodeURIComponent(text)}`;

export const quoteMessage = (item?: string) =>
  item
    ? `Olá! Vi "${item}" no site da Alto Relevo e quero um orçamento.`
    : "Olá! Quero um orçamento de impressão 3D.";

export const nav = [
  { href: "/catalogo/", label: "Catálogo" },
  { href: "/#processo", label: "Como funciona" },
  { href: "/empresas/", label: "Para empresas" },
  { href: "/#perguntas", label: "Perguntas" },
];
