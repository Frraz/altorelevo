/**
 * Textos da home. Regras: frases concretas, sem slogan, e só o que a máquina e o
 * serviço garantem (sem prazos, preços ou números de clientes inventados).
 */

export const hero = {
  title: "Impressão 3D sob medida, feita em Rondon do Pará.",
  lede:
    "Chaveiro com nome, miniatura do seu pet, peça de reposição, brinde com a sua marca. Você manda a ideia pelo WhatsApp, a gente modela, imprime em até 4 cores e envia para qualquer cidade do Brasil.",
  primary: "Pedir orçamento no WhatsApp",
  secondary: "Ver o catálogo",
};

/** Peças que giram na vitrine 3D do topo (modelos em /public/modelos). */
export const showcase = [
  { slug: "dragao-articulado", name: "Dragão articulado", note: "Seda em degradê, 24 segmentos que se mexem" },
  { slug: "luminaria-litofania", name: "Luminária de litofania", note: "A imagem aparece quando a luz acende" },
  { slug: "chaveiro-nome", name: "Chaveiro com nome", note: "Duas cores, qualquer nome, com argola" },
  { slug: "letreiro-3d", name: "Letreiro com nomes", note: "Dourado sobre creme, para casamento ou quarto" },
  { slug: "suporte-celular", name: "Suporte de celular", note: "Na inclinação e na cor que você quiser" },
] as const;

export const specs = [
  { value: "4 cores", label: "na mesma peça, trocadas pela máquina durante a impressão" },
  { value: "25,6 cm", label: "de lado por peça; maiores saem em partes e são montadas" },
  { value: "PLA, PETG e TPU", label: "do decorativo ao funcional e ao flexível" },
  { value: "Todo o Brasil", label: "enviamos de Rondon do Pará (PA) para qualquer cidade" },
];

export const solutions = {
  title: "O que dá para resolver imprimindo",
  lede: "Na maioria das vezes a pessoa chega com um problema, não com um arquivo 3D. Estes são os mais comuns.",
  items: [
    {
      slug: "peca-reposicao",
      title: "Quebrou e ninguém vende a peça",
      body: "Botão de fogão, engrenagem, trava de janela, pé de móvel. Mande uma foto com uma régua do lado e a gente refaz na medida.",
    },
    {
      slug: "miniatura-pet",
      title: "Presente que não existe em loja",
      body: "A miniatura do cachorro da família, o nome da pessoa em três cores, a serra da cidade dela em relevo.",
    },
    {
      slug: "topo-de-bolo",
      title: "Festa com a cara do aniversariante",
      body: "Topo de bolo com nome e idade, lembrancinhas com as iniciais, enfeites nas cores do tema.",
    },
    {
      slug: "organizador-gaveta",
      title: "Gaveta, mesa e parede em ordem",
      body: "Organizadores na medida exata da sua gaveta, suporte para o celular, ganchos para chaves e bolsas.",
    },
    {
      slug: "brinde-com-logo",
      title: "Sua marca na mão do cliente",
      body: "Porta-cartões, chaveiros e displays de balcão com o logo em relevo, nas cores certas da marca.",
    },
    {
      slug: "modelo-didatico",
      title: "Aula que dá para pegar na mão",
      body: "DNA, placas em braile, maquetes. Material didático que o aluno toca, gira e entende.",
    },
  ],
};

export const occasions = {
  title: "Ideias por ocasião",
  lede: "Tudo aqui muda do seu jeito: nome, cor, tamanho, foto.",
  tabs: [
    { id: "aniversario", label: "Aniversário", slugs: ["topo-de-bolo", "lembrancinhas", "chaveiro-nome", "luminaria-litofania", "miniatura-pet"] },
    { id: "familia", label: "Dia das Mães e dos Pais", slugs: ["porta-retrato-litofania", "miniatura-pet", "letreiro-3d", "vaso-parametrico", "chaveiro-nome"] },
    { id: "casamento", label: "Casamento", slugs: ["letreiro-3d", "lembrancinhas", "porta-retrato-litofania", "topo-de-bolo", "luminaria-litofania"] },
    { id: "casa", label: "Para a casa", slugs: ["vaso-parametrico", "mapa-topografico", "escultura-low-poly", "ganchos-suportes", "organizador-gaveta", "suporte-celular"] },
    { id: "geek", label: "Geek", slugs: ["dragao-articulado", "miniaturas-rpg", "organizador-board-game", "cosplay", "suporte-controle"] },
    { id: "empresa", label: "Empresa", slugs: ["brinde-com-logo", "display-pdv", "placas-sinalizacao", "prototipo-produto", "maquete"] },
  ],
};

export const steps = [
  {
    title: "Conversa",
    body: "Você conta pelo WhatsApp o que quer: para que serve, tamanho, cores e quando precisa. Pode mandar foto, rascunho ou link de referência.",
  },
  {
    title: "Modelagem",
    body: "Se ainda não existe arquivo 3D, a gente modela. Você vê a prévia e pede ajustes antes de qualquer impressão.",
  },
  {
    title: "Impressão",
    body: "O modelo é fatiado em camadas e impresso na Bambu Lab A1, com até quatro filamentos trocando sozinhos no AMS Lite.",
  },
  {
    title: "Acabamento",
    body: "Tiramos os suportes, conferimos medidas e encaixes e limpamos as rebarbas antes de embalar.",
  },
  {
    title: "Entrega",
    body: "Retirada em Rondon do Pará ou envio para a sua cidade, em qualquer lugar do Brasil. O frete vem junto no orçamento.",
  },
];

export const colorSection = {
  title: "Cores e acabamento",
  body: "A cor sai do próprio filamento, e o que a máquina não faz a gente pinta à mão.",
  points: [
    {
      title: "Até 4 cores direto da máquina",
      body: "O AMS Lite troca o filamento sozinho durante a impressão. No mapa ao lado, o mar, a mata e os picos saem em cores diferentes na mesma peça.",
    },
    {
      title: "Pintura à mão",
      body: "Para detalhes finos, degradês, sombras ou qualquer cor fora do carretel, a peça recebe primer e pintura à mão.",
    },
  ],
  hint: "Troque os carretéis do mapa",
  drag: "Arraste o mapa para girar.",
  cru: "Impressa em PLA cinza",
  pintado: "A mesma peça pintada à mão",
};

export const materials = [
  { name: "PLA", body: "Fosco, com cores firmes. Decoração, presentes e miniaturas." },
  { name: "PLA seda", body: "Brilho acetinado, quase metálico. Vasos, esculturas e vitrine." },
  { name: "PETG", body: "Aguenta mais calor e esforço. Peças funcionais e uso externo." },
  { name: "TPU", body: "Flexível como borracha. Capas, vedações e pés antiderrapantes." },
];

export const custom = {
  title: "Comece com o que você tiver.",
  lede: "Não precisa saber modelar nem ter arquivo. Qualquer um destes já serve:",
  items: [
    {
      slug: "miniatura-pet",
      title: "Uma foto",
      body: "Do objeto, do pet ou da peça quebrada. Uma régua ao lado ajuda a acertar a medida.",
    },
    {
      slug: "suporte-celular",
      title: "Um rascunho",
      body: "No papel mesmo, com as medidas que você souber. O resto a gente pergunta.",
    },
    {
      slug: "prototipo-produto",
      title: "Um arquivo",
      body: "STL, 3MF, OBJ ou STEP. Imprimimos direto ou ajustamos o modelo para a peça sair firme.",
    },
  ],
};

export const business = {
  title: "Sua marca em objetos que ficam na mesa do cliente.",
  body:
    "O logo sai em relevo e nas cores da marca, como nesta placa da própria Alto Relevo. Brindes, displays de balcão, placas, protótipos e maquetes, com uma amostra para aprovar antes do lote.",
  cta: "Ver soluções para empresas",
};

export const faq = [
  {
    q: "Vocês atendem a minha cidade?",
    a: "Sim. A Alto Relevo fica em Rondon do Pará, no Pará, e envia para qualquer cidade do Brasil. O atendimento é todo pelo WhatsApp, do orçamento à entrega.",
  },
  {
    q: "Que arquivos vocês aceitam?",
    a: "STL, 3MF, OBJ e STEP. Se você não tem arquivo, mande foto, desenho ou referência: a modelagem entra no orçamento.",
  },
  {
    q: "Qual o tamanho máximo de uma peça?",
    a: "25,6 × 25,6 × 25,6 cm de uma vez. Peças maiores são divididas, impressas em partes e montadas com encaixe ou cola.",
  },
  {
    q: "Quantas cores uma peça pode ter?",
    a: "Até quatro na mesma impressão. Com mais cores, a peça sai em partes separadas que se encaixam.",
  },
  {
    q: "Quanto custa?",
    a: "Depende do tamanho, do material, do tempo de máquina e de precisar ou não de modelagem. Mande a ideia e você recebe o valor antes de qualquer impressão.",
  },
  {
    q: "Quanto tempo demora?",
    a: "O prazo vem no orçamento, junto com o valor, e depende do tamanho da peça e da fila. Para festas e eventos, avise a data logo na primeira mensagem.",
  },
  {
    q: "Vocês pintam as peças à mão?",
    a: "Sim. Além das até quatro cores direto da máquina, fazemos pintura à mão para detalhes, degradês e cores que não existem em filamento. A pintura entra no orçamento.",
  },
  {
    q: "A peça aguenta sol e calor?",
    a: "O PLA amolece perto dos 60 °C, como dentro de um carro no sol. Para essas situações usamos PETG, que aguenta mais calor.",
  },
  {
    q: "Dá para imprimir com a minha marca?",
    a: "Sim. Mande o logo em vetor (SVG, PDF ou AI) e as cores. Para lotes, fazemos uma amostra antes.",
  },
  {
    q: "Como recebo a peça?",
    a: "Você retira em Rondon do Pará ou recebe em casa. O envio vai para todo o Brasil e o frete entra no orçamento.",
  },
];

export const finalCta = {
  title: "Conta pra gente o que você quer imprimir.",
  body: "Mande uma foto, um desenho ou só a ideia. A resposta vem com valor e prazo, antes de qualquer impressão.",
  cta: "Chamar no WhatsApp",
};
