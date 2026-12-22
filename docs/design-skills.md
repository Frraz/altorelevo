# Skills de Design para Claude Code

> **Guia de referência — novembro de 2026**
> Seleção de 10 skills para criar interfaces web com identidade visual, UI/UX consistente, motion design, experiências 3D, copywriting, SEO, performance e acessibilidade.

## Objetivo

Construir experiências web profissionais, memoráveis e bem executadas — sem sacrificar usabilidade, desempenho, acessibilidade ou clareza de conteúdo. **As skills são ferramentas complementares, não substitutos de uma direção de arte e de critérios técnicos definidos para cada projeto.**

## Índice rápido

| # | Skill | Autor / mantenedor | Especialidade | Momento de uso |
|---|---|---|---|---|
| 01 | [Frontend Design](#01-frontend-design) | Anthropic | Direção de arte e implementação visual | Concepção |
| 02 | [UI/UX Pro Max](#02-uiux-pro-max) | NextLevelBuilder | Design system e decisões de UI/UX | Planejamento |
| 03 | [Impeccable](#03-impeccable) | Paul Bakaus | Crítica visual e refinamento | Revisão |
| 04 | [Animate](#04-animate) | Emil Kowalski | Microinterações e motion | Implementação |
| 05 | [GSAP ScrollTrigger](#05-gsap-scrolltrigger) | Claude Design Skillstack | Animações de rolagem e storytelling | Implementação avançada |
| 06 | [React Three Fiber](#06-react-three-fiber) | Claude Design Skillstack | 3D interativo no React | Quando necessário |
| 07 | [Copywriting](#07-copywriting) | Corey Haines | Clareza, persuasão e conversão | Conteúdo |
| 08 | [SEO Audit](#08-seo-audit) | Corey Haines | Auditoria de SEO | Pré-lançamento |
| 09 | [React Best Practices](#09-react-best-practices) | Vercel | Arquitetura e performance | Durante o desenvolvimento |
| 10 | [Web Design Guidelines](#10-web-design-guidelines) | Vercel | UX, acessibilidade e qualidade | Validação final |

---

## 1. Direção de arte, UI/UX e refinamento

### 01. Frontend Design

**Mantenedor:** Anthropic
**Foco:** direção artística, tipografia, composição, identidade visual e desenvolvimento de interfaces com personalidade.

Apoia a criação de interfaces que não pareçam templates genéricos gerados por IA. Favorece escolhas visuais deliberadas, vinculadas à proposta de cada produto.

**Use para:** definir linguagem visual, construir landing pages, estabelecer hierarquia tipográfica e transformar conceitos criativos em código.

- [Repositório oficial](https://github.com/anthropics/skills)
- [Arquivo da skill](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md)

**Instalação — terminal:**

```bash
npx skills add anthropics/skills --skill frontend-design -a claude-code
```

### 02. UI/UX Pro Max

**Mantenedor:** NextLevelBuilder
**Foco:** referências de estilos, paletas, tipografia, padrões de UX e design systems.

Ajuda a estabelecer consistência visual e decisões de interface antes da construção de componentes. Pode gerar uma base de design system específica para o projeto.

**Use para:** escolher direções de UI/UX, sistematizar tokens, documentar padrões e manter consistência entre telas.

- [Repositório oficial](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)

**Instalação — terminal (CLI):**

```bash
npx ui-ux-pro-max-cli init --ai claude
```

**Alternativa — dentro do Claude Code:**

```text
/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill
/plugin install ui-ux-pro-max@ui-ux-pro-max-skill
```

> Escolha um dos métodos de instalação; não é necessário instalar pelos dois.

### 03. Impeccable

**Autor:** Paul Bakaus
**Foco:** crítica de design, melhoria de alinhamento, espaçamento, hierarquia e acabamento.

Complementa as duas anteriores ao avaliar a interface implementada e sugerir correções específicas em vez de reiniciar o design do zero.

**Use para:** auditorias de acabamento, revisão de telas e identificação de inconsistências visuais.

- [Site oficial](https://impeccable.style/)
- [Repositório oficial](https://github.com/pbakaus/impeccable)

**Instalação — terminal:**

```bash
npx impeccable install
```

Após instalar e reiniciar o Claude Code, consulte a documentação sobre `/impeccable init` e verificações automáticas, quando disponíveis.

> **Regra de prioridade:** Frontend Design propõe a linguagem visual; UI/UX Pro Max ajuda a organizá-la; Impeccable critica o resultado. Em caso de conflito, prevalecem o briefing e o design system aprovados do projeto.

---

## 2. Motion design e experiências imersivas

### 04. Animate

**Autor:** Emil Kowalski
**Foco:** animações de interface, microinterações, transições, curvas, duração e feedback visual.

Orienta animações com propósito — não apenas efeitos decorativos — em botões, menus, modais, cards, estados e gestos.

**Use para:** microinterações naturais, transições de estado e movimento com acabamento profissional.

- [Repositório oficial](https://github.com/emilkowalski/skills)
- [Arquivo da skill](https://github.com/emilkowalski/skills/blob/main/skills/animate/SKILL.md)

**Instalação — terminal:**

```bash
npx skills add emilkowalski/skills --skill animate -a claude-code
```

### 05. GSAP ScrollTrigger

**Mantenedor:** Claude Design Skillstack — freshtechbro
**Foco:** timelines, parallax, animações atreladas ao scroll, seções fixadas e scrollytelling.

Ideal para sequências visuais em landing pages editoriais e experiências narrativas mais complexas.

**Use para:** transições entre seções, coreografias na rolagem e narrativas cinematográficas.

- [Repositório e documentação](https://github.com/freshtechbro/claudedesignskills)

**Instalação:** veja a [seção de plugins do Claude Code](#plugins-de-3d-e-scroll-dentro-do-claude-code).

### 06. React Three Fiber

**Mantenedor:** Claude Design Skillstack — freshtechbro
**Foco:** 3D interativo, cenas WebGL em React, câmeras, materiais e interação com mouse/scroll.

Indicado quando o 3D acrescenta valor à experiência. Para conceitos mais próximos do Three.js puro, use também a extensão opcional `threejs-webgl`.

**Use para:** fundos 3D, objetos interativos, partículas, cenas imersivas e visualizações tridimensionais.

- [Repositório e documentação](https://github.com/freshtechbro/claudedesignskills)
- [React Three Fiber — documentação da tecnologia](https://r3f.docs.pmnd.rs/)

**Instalação:** veja a [seção de plugins do Claude Code](#plugins-de-3d-e-scroll-dentro-do-claude-code).

> **Cuidados com animação e 3D:** estabeleça limites para uso de GPU, carregamento, dispositivos móveis e `prefers-reduced-motion`. Use CSS para animações simples e reserve GSAP/3D para necessidades concretas. A skill não instala automaticamente todas as bibliotecas de runtime da aplicação.

---

## 3. Conteúdo e descoberta

### 07. Copywriting

**Autor:** Corey Haines
**Foco:** títulos, subtítulos, proposta de valor, chamadas para ação e mensagens orientadas ao público.

Evita que a interface tenha grande impacto visual, mas comunique mal aquilo que oferece.

**Use para:** headlines, CTAs, texto de landing pages, diferenciais e mensagens de conversão.

- [Repositório oficial](https://github.com/coreyhaines31/marketingskills)
- [Arquivo da skill](https://github.com/coreyhaines31/marketingskills/blob/main/skills/copywriting/SKILL.md)

**Instalação conjunta com SEO Audit:** veja [comandos de marketing](#copywriting-e-seo-audit--terminal).

### 08. SEO Audit

**Autor:** Corey Haines
**Foco:** diagnóstico de SEO técnico, indexação, metadados, estrutura de conteúdo e rastreabilidade.

Ajuda a descobrir problemas que dificultem a compreensão e indexação da página pelos mecanismos de busca.

**Use para:** auditar páginas prontas, identificar falhas técnicas e organizar correções antes ou depois do lançamento.

- [Repositório oficial](https://github.com/coreyhaines31/marketingskills)
- [Arquivo da skill](https://github.com/coreyhaines31/marketingskills/blob/main/skills/seo-audit/SKILL.md)

**Instalação conjunta:** veja [comandos de marketing](#copywriting-e-seo-audit--terminal).

---

## 4. Engenharia, performance e validação

### 09. React Best Practices

**Mantenedor:** Vercel
**Foco:** boas práticas de React/Next.js, carregamento, renderização, busca de dados e bundles.

Ajuda a controlar o custo técnico de interfaces sofisticadas e prevenir regressões de performance.

**Use para:** implementação e revisão de componentes React, otimização de dados e tamanho de JavaScript.

- [Repositório oficial](https://github.com/vercel-labs/agent-skills)
- [Arquivo da skill](https://github.com/vercel-labs/agent-skills/blob/main/skills/react-best-practices/SKILL.md)

**Instalação conjunta com Web Design Guidelines:** veja [comandos da Vercel](#react-best-practices-e-web-design-guidelines--terminal).

### 10. Web Design Guidelines

**Mantenedor:** Vercel
**Foco:** revisão de usabilidade, acessibilidade e qualidade de interfaces web.

Funciona como checklist de qualidade para navegação, formulários, estados interativos e consistência antes da publicação.

**Use para:** auditoria de UX, navegação por teclado, estados de foco e acessibilidade.

- [Repositório oficial](https://github.com/vercel-labs/agent-skills)
- [Arquivo da skill](https://github.com/vercel-labs/agent-skills/blob/main/skills/web-design-guidelines/SKILL.md)

**Instalação conjunta:** veja [comandos da Vercel](#react-best-practices-e-web-design-guidelines--terminal).

---

## 5. Instalação — referência centralizada

### Skills instaladas via terminal

Execute os comandos **no terminal**, preferencialmente na pasta do projeto quando desejar instalação local. Verifique pré-requisitos do Node.js/npm e as opções apresentadas pelos instaladores.

```bash
# 01 — Anthropic: direção de arte
npx skills add anthropics/skills --skill frontend-design -a claude-code

# 02 — NextLevelBuilder: sistema visual
npx ui-ux-pro-max-cli init --ai claude

# 03 — Impeccable: refinamento
npx impeccable install

# 04 — Emil Kowalski: motion
npx skills add emilkowalski/skills --skill animate -a claude-code

# 07 e 08 — Corey Haines: conteúdo e SEO
npx skills add coreyhaines31/marketingskills --skill copywriting seo-audit -a claude-code

# 09 e 10 — Vercel: React e qualidade web
npx skills add vercel-labs/agent-skills --skill vercel-react-best-practices web-design-guidelines -a claude-code
```

### Copywriting e SEO Audit — terminal

```bash
npx skills add coreyhaines31/marketingskills --skill copywriting seo-audit -a claude-code
```

### React Best Practices e Web Design Guidelines — terminal

```bash
npx skills add vercel-labs/agent-skills --skill vercel-react-best-practices web-design-guidelines -a claude-code
```

### Plugins de 3D e scroll — dentro do Claude Code

Os comandos abaixo são **comandos de chat do Claude Code**, e não comandos do Bash/PowerShell.

```text
# Primeiro, adicionar o marketplace
/plugin marketplace add freshtechbro/claudedesignskills

# 05 — GSAP ScrollTrigger
/plugin install gsap-scrolltrigger

# 06 — React Three Fiber
/plugin install react-three-fiber

# Opcional — Three.js / WebGL
/plugin install threejs-webgl
```

> Confirme, no gerenciador de plugins do Claude Code, os nomes e a disponibilidade das extensões caso a sintaxe mude. Evite instalações duplicadas e avalie o código de repositórios de terceiros antes de executá-lo.

---

## 6. Fluxo recomendado de trabalho

| Etapa | Skill principal | Entrega esperada |
|---|---|---|
| 1. Briefing e público-alvo | Copywriting | Proposta de valor, estrutura textual e objetivo da página |
| 2. Direção visual | Frontend Design | Conceito artístico, composição e identidade |
| 3. Design system | UI/UX Pro Max | Cores, tipografia, espaçamentos, componentes e estados |
| 4. Implementação | Frontend Design + React Best Practices | Componentes funcionais, responsivos e eficientes |
| 5. Microinterações | Animate | Feedback visual discreto e coeso |
| 6. Experiência avançada (opcional) | GSAP ScrollTrigger + React Three Fiber | Scroll narrativo e 3D apenas onde fizerem sentido |
| 7. Revisão estética | Impeccable | Ajustes de hierarquia, ritmo visual e acabamento |
| 8. Validação | Web Design Guidelines + SEO Audit | Correções de UX, acessibilidade e SEO |
| 9. Performance final | React Best Practices | Carregamento, estabilidade visual e bundle revisados |

### Critérios mínimos de aprovação

- [ ] Existe um briefing claro, público definido e direção de arte documentada.
- [ ] A identidade visual e os tokens são consistentes entre páginas.
- [ ] Conteúdo, hierarquia tipográfica e CTAs estão claros.
- [ ] Layout funciona em celular, tablet e desktop.
- [ ] Navegação por teclado, foco visível e contraste foram validados.
- [ ] Animações respeitam `prefers-reduced-motion` e não bloqueiam interação.
- [ ] Elementos 3D têm fallback e não comprometem a usabilidade.
- [ ] Imagens, fontes e JavaScript foram otimizados.
- [ ] Metadados, headings e indexação foram revisados.
- [ ] A revisão final foi feita também em navegador e dispositivo real, não só pelo agente.

## 7. Princípios para evitar conflitos entre skills

1. **Briefing e identidade do produto prevalecem** sobre sugestões genéricas de qualquer skill.
2. **Design system é a fonte de verdade** para tokens, componentes e padrões visuais.
3. **Menos efeitos, mais intenção:** animações e 3D devem reforçar conteúdo ou navegação.
4. **Acessibilidade e performance não são opcionais** mesmo em páginas visualmente ousadas.
5. **Não invoque todas as skills a cada tarefa.** Selecione apenas as necessárias para reduzir ruído e sugestões contraditórias.
6. **Revise o resultado humano e tecnicamente:** nenhuma skill garante automaticamente alta qualidade.

---

## Fontes principais

- [Anthropic Skills](https://github.com/anthropics/skills)
- [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
- [Impeccable](https://impeccable.style/)
- [Emil Kowalski Skills](https://github.com/emilkowalski/skills)
- [Claude Design Skillstack](https://github.com/freshtechbro/claudedesignskills)
- [Corey Haines Marketing Skills](https://github.com/coreyhaines31/marketingskills)
- [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills)

*Última organização: 10/11/2026. Consulte os repositórios antes de instalar: comandos, nomes de plugins e dependências podem mudar.*
