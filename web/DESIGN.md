# Alto Relevo — sistema de design do site

## Ideia
O site é um estúdio de impressão 3D. O vocabulário visual vem do ofício: linhas de
camada, bico extrusor, mesa de impressão, os 4 carretéis do AMS. **Um** elemento ousado:
no hero, o símbolo aprovado vira uma placa em alto relevo real (WebGL) sendo impressa
camada por camada. O resto da página é quieto, preciso e editorial.

## Cor (marca aprovada + derivados)
| token | hex | uso |
|---|---|---|
| `wine-950` | `#1E050C` | fundo mais profundo (rodapé, cena 3D) |
| `wine-900` | `#350C17` | fundo principal (vinho da marca) |
| `wine-800` | `#4A1424` | superfícies elevadas sobre vinho |
| `wine-700` | `#6B2235` | bordas e divisórias sobre vinho |
| `gold-400` | `#E2AF54` | dourado da marca: ação primária, destaques |
| `gold-600` | `#A9762B` | dourado escuro: texto dourado sobre creme, ícones |
| `cream-100` | `#F5EEDC` | creme da marca: texto sobre vinho; fundo das seções claras |
| `cream-300` | `#D9C7A8` | texto secundário sobre vinho |
| `ink` | `#2A0911` | texto sobre creme |

Contraste (WCAG): creme sobre vinho-900 ≈ 14:1; cream-300 sobre vinho-900 ≈ 9:1;
dourado sobre vinho-900 ≈ 7,6:1; ink sobre creme ≈ 16:1; gold-600 sobre creme ≈ 3,4:1
(só ≥ 24 px ou ícones).

## Tipografia
Uma família só: **Montserrat** (a da marca). Personalidade por peso e escala, não por
mistura de fontes.
- Display: 800, tracking −0,03 em, entrelinha 0,95.
- Títulos de seção: 700, −0,02 em.
- Texto: 400/500, 17–19 px, entrelinha 1,6, até ~68 caracteres por linha.
- Números de especificação: `font-variant-numeric: tabular-nums`.
- Sem caixa-alta em rótulos, sem palavra destacada em itálico/cor dentro de títulos.
Escala (rem): 0,875 · 1 · 1,125 · 1,375 · 1,75 · 2,5 · 3,5 · clamp(3,25 → 7,5).

## Layout
- Grade de 12 colunas, largura máx. 1320 px, margens fluidas (clamp 20 → 64 px).
- Texto sempre alinhado à esquerda; nada centralizado exceto o CTA final.
- Ritmo vinho → creme → vinho: as seções claras abrigam o catálogo (fotos respiram).
- Raios: 6 px em botões e campos, 10 px em imagens. Sem sombra genérica; profundidade
  vem de camadas de cor (vinho-800 sobre vinho-900), como as faces do logo.
- Motivo de camada: linhas horizontais de 1 px com 4 px de passo, só em dois lugares
  (fundo do hero e rodapé), nunca como decoração em cards.

## Movimento
- Um momento orquestrado: o hero (impressão do símbolo + título revelado em faixas, como
  camadas). Depois disso, o movimento responde ao scroll (processo fixado com scrub) ou à
  ação do usuário (cores do AMS, filtros, diálogo).
- Curva padrão `cubic-bezier(.2,.7,.1,1)`; 200 ms para interface, 600–900 ms para revelações.
- `prefers-reduced-motion`: cenas 3D param no quadro final; sem scroll suave; sem scrub.

## Voz
Direta, concreta, sem exagero. Só promessas comprováveis (capacidades da máquina e do
serviço). Botões dizem o que acontece: "Pedir orçamento", "Ver o catálogo".
