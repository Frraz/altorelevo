import { faq } from "@/content/home";
import { site } from "@/content/site";
import { Hero } from "@/components/home/hero";
import { Business, Custom, Faq, FinalCta, Occasions, Solutions, Specs } from "@/components/home/sections";
import { Process } from "@/components/home/process";
import { Colors } from "@/components/home/colors";
import { JsonLd } from "@/components/json-ld";

export default function Home() {
  return (
    <>
      <JsonLd
        data={[
          {
            "@context": "https://schema.org",
            "@type": "ProfessionalService",
            name: site.name,
            description: site.description,
            url: site.url,
            logo: `${site.url}/icons/icon-512.png`,
            image: `${site.url}/og/og-home.png`,
            ...(site.city && {
              address: { "@type": "PostalAddress", addressLocality: site.city, addressRegion: site.region, addressCountry: "BR" },
            }),
            areaServed: { "@type": "Country", name: "Brasil" },
            knowsAbout: ["Impressão 3D", "Modelagem 3D", "Prototipagem", "Brindes personalizados"],
          },
          {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            mainEntity: faq.map((f) => ({
              "@type": "Question",
              name: f.q,
              acceptedAnswer: { "@type": "Answer", text: f.a },
            })),
          },
        ]}
      />
      <Hero />
      <Specs />
      <Solutions />
      <Occasions />
      <Process />
      <Colors />
      <Custom />
      <Business />
      <Faq />
      <FinalCta />
    </>
  );
}
