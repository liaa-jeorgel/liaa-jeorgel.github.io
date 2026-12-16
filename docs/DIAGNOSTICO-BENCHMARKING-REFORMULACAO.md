# Diagnóstico, Benchmarking e Relatório de Reformulação — PM2.5 Luanda

**Data da reformulação:** 15/12/2026  
**Projecto:** Previsão de Curto Prazo de PM2.5 com IA em Contexto Urbano Angolano  
**Autor:** Jeorgel Chitende · PPGES / UNIPAMPA · Disciplina LIAA (2026/2)  
**Repositório:** `liaa-jeorgel.github.io`

---

## 1. Diagnóstico inicial do site (versão anterior — commit `2741cff`)

### 1.1 Indicadores de avaliação registados
- **Referência histórica inicial reportada pelo autor:** Progresso 4/5 · Qualidade do site 3/5 · Qualidade dos vídeos 0/5 (antes das entregas visuais de 24–26/11).
- **Avaliação oficial mais recente verificada na página da disciplina (`jeorgel-pm25.html`):** Progresso 4/5 · Mérito 4/5 · Site 4/5 · Qualidade do site 4/5 · Vídeos 4/5 · Assiduidade 1,2/5.

### 1.2 Problemas identificados na análise integral do código
1. **Excesso de volume textual e densidade cognitiva:** `index.html` apresentava **3.727 palavras visíveis** em apenas 63 linhas HTML altamente compactadas, somando **10.799 palavras brutas / 6.687 visíveis** em `metodo.html` (com 27 blocos `<details>`) e **1.855 palavras visíveis** em `pm25.html`.
2. **Secções fundamentais ocultas (`hidden`):** As secções `#projectos-relacionados` e `#autor` possuíam o atributo `hidden` directamente no `<section>` (e regra `!important` no CSS até na impressão), tornando os trabalhos relacionados invisíveis para o visitante.
3. **Ausência de fluxograma interactivo completo no topo:** `#metodologia` resumia apenas 4 operações de preparação em cartões estáticos, sem representar o percurso integral das **9 etapas** (da aquisição à apresentação dos resultados) nem permitir inspecção imediata de entradas, processamento e saídas.
4. **Limitações nos gráficos científicos:** Os gráficos dependiam de ficheiros SVG pré-renderizados estáticos com um slider diário único, sem zoom temporal por arrasto (brush), sem filtro mensal, sem sobreposição meteorológica na mesma vista, sem histograma de distribuição ou sazonalidade mensal, e sem painel comparativo «Bruto vs. Preparado».
5. **Ausência de demonstração dinâmica do dataset multivariado:** A transformação das duas fontes em 39 atributos e 3 conjuntos independentes (1, 3 e 6 h) era descrita apenas em texto/números estáticos, sem simulador causal interactivo nem distinção explícita «3 Horizontes ≠ 3 Modelos».
6. **Evolução sem matriz «Combinado vs. Entregue»:** A secção `#evolucao` apresentava 6 etapas genéricas em tablist, sem cruzar as 9 etapas metodológicas com os marcos cronológicos combinados nas aulas (08/09 a 24/11) e sem filtros por estado.
7. **Trabalhos relacionados sem tabelas técnicas comparativas:** Os 4 projectos ligados no mapa oficial não possuíam comparação estruturada de abordagem de IA, metodologia, métricas e artefactos, e a tabela científica estava isolada em `metodo.html#literatura` apenas com 3 textos metodológicos clássicos (Breiman, Hochreiter, Hyndman).
8. **Navegação e hierarquia:** O cabeçalho usava duas linhas em desktop, empurrando o conteúdo principal para baixo, e o vídeo ficava no fim da secção `#materiais`.

### 1.3 O que foi preservado e reutilizado
- Identidade visual original (`#f96501` laranja, `#b84b00` acento forte, `#fffefa` papel, `#171d19` escuro editorial, Georgia + Inter/system-ui + monospace, dark mode automático).
- Todos os derivados auditados em `assets/data/` (`audit.json`, `serie-diaria.csv`, `cobertura-mensal.csv`, `exemplo-horario.csv`, `lacunas.json`, `luanda-map-statistics.json`) e `assets/materiais/preparacao-pm25.pdf`.
- Páginas especializadas `metodo.html` e `pm25.html` mantidas integralmente compatíveis.
- Vídeo educativo v1 (`assets/video/pm25-luanda.mp4`) e scripts de acessibilidade (`reading-progress.js`, `motion.js`, `world-map.js`, `video-guide.js`).

---

## 2. Relatório de benchmarking (projectos da turma + página oficial)

| Critério | BuraqueiraBench | MulitaMiner | PRD2Spec | ReconAI | Aplicação em PM2.5 Luanda |
|---|---|---|---|---|---|
| **Extensão textual** | ~4.533 palavras | ~2.144 palavras | ~558 palavras | ~5.904 palavras | Redução da prosa editorial principal para ~1.740 palavras (entre 1.250 e 1.800). |
| **Arquitectura & Nav** | Topo com 10 links (quebra em 2 linhas a 1280px) | Topo compacto com menu limpo | Topo minimalista 7 links + botão Demo | Mapa do Metro de Londres (10 estações) | Barra superior numa única linha em desktop, sem quebra de linha, com indicador de progresso. |
| **Storytelling** | Guia de campo naturalista com 12 corujas | Títulos orientados a tese + 4 KPIs no Hero | Prova imediata lado a lado no Hero | Pergunta central + estações temáticas | Abertura com pergunta clara, 4 KPIs reais e fluxograma de 9 etapas logo na 2.ª secção. |
| **Pipeline** | Processo 5 passos + controlo de retro-tradução | 5 passos (IA isolada na etapa 3) | 4 passos determinístico-primeiro | M1–M4 + integração PTES | 9 etapas clicáveis divididas em Aplicação de Preparação (1–4) vs Modelação (5–9). |
| **Evolução** | Tabela `#prova` (Combinado vs Hoje) + Gantt + `✦` extras | Arquivo de 10 tarefas + 8 post-mortems | Foco directo nos resultados finais | 7 rondas R1–R7 + marcação `Em obras` | Tabela cronológica «Combinado vs. Entregue» das 9 etapas e aulas, com filtros por estado. |
| **Dados & Interacção** | 70 SVGs + alternadores de tradutores/limiares | Tabelas expansíveis + schemas JSON reais | Demo interactiva de proveniência no browser | Matriz filtrável de 320 execuções + ICs | Painel de 4 abas com zoom/brush em CSV real, histograma, comparação Bruto/Preparado e simulador multivariado. |
| **Vídeo** | CTA no Hero + topo + 13 vídeos | Secção dedicada após o pipeline | Sem vídeo (demo interactiva) | Secção dedicada no fim (`<video>`) | CTA no Hero + nav + secção dedicada `#video` com v1 (2:25) e storyboard v2 (9 cenas). |

---

## 3. Plano de melhorias implementadas (por fases)

1. **Fase 1 (Diagnóstico & Benchmarking):** Auditoria completa do repositório, leitura dos dados auditados (`audit.json`, `preparacao-pm25.pdf`, CSVs) e inspecção ao vivo dos 5 URLs de referência.
2. **Fase 2 (Arquitectura & Simplificação):** Criação de `assets/portal.css` (isolado para não quebrar `metodo.html` e `pm25.html`), redução da prosa editorial principal para ~1.740 palavras, reestruturação em 11 secções lógicas e uso de `<details>` para documentação acessória.
3. **Fase 3 (Pipeline Interactivo):** Novo módulo `assets/pipeline.js` + secção `#pipeline` com 9 etapas clicáveis, navegação por teclado, divisão C4 (Aplicação vs Modelação) e inspector imediato com Entradas/Processamento/Saídas/Evidência.
4. **Fase 4 (Visualização Científica):** Novo módulo `assets/scientific-charts.js` alimentado por `serie-diaria.csv`, `lacunas.json` e `exemplo-horario.csv`, oferecendo 4 abas: Série Temporal com zoom/brush/filtro mensal/overlay meteo/30 lacunas; Distribuição & Sazonalidade; Bruto vs. Preparado; Horizontes 1/3/6 h com representação esquemática explícita.
5. **Fase 5 (Dataset Multivariado):** Novo módulo `assets/dataset-demo.js` com simulador em tempo real na origem `t` calculando lags (`1, 3, 6, 24 h`) e médias móveis (`3, 6, 24 h`), barreira anti-vazamento, matriz «3 Horizontes ≠ 3 Modelos», filtro dos 39 atributos e acesso directo à aplicação funcional hospedada.
6. **Fase 6 (Evolução & Trabalhos Relacionados):** Novo módulo `assets/portal-tabs.js`, tabela «Combinado vs. Entregue» cobrindo 9 etapas e aulas (08/09–24/11) e remoção do `hidden` de Trabalhos Relacionados com criação da **Tabela A** (9 projectos da disciplina) e **Tabela B** (5 estudos com DOI verificados).
7. **Fase 7 (Comunicação Audiovisual):** Secção `#video` destacada no topo/menu, mantendo v1 real e documentando o roteiro e storyboard completos da v2 em `docs/ROTEIRO-STORYBOARD-VIDEO.md`.
8. **Fase 8 (Validação):** Verificação de sintaxe JS, contagem de palavras, integridade de links, testes em servidor local nos viewports 1440px, 768px e 360px.

---

## 4. Matriz de rastreabilidade das orientações do professor

| Orientação / Requisito | Secção / Ficheiro | Evidência concreta implementada |
|---|---|---|
| Reduzir texto para 1.250–1.800 palavras | `index.html` | Prosa editorial principal reduzida de 3.727 para ~1.740 palavras; detalhes em `<details>` e `metodo.html`. |
| Objectivo geral em 1 frase + 3 cartões (Preparar, Prever, Avaliar) | `index.html#objectivos` | Frase única em `h2.question` + 3 cartões exactos em `.research-goals`. |
| Fluxograma interactivo de 9 etapas no início | `index.html#pipeline`, `assets/pipeline.js` | 9 etapas clicáveis logo após o Hero, com inspector Entradas/Processamento/Saídas e scroll suave. |
| Conheça o PM2.5 + mapa global | `index.html#contexto`, `pm25.html`, `assets/world-map.js` | Diagrama comparativo de escala SVG (`Cabelo` vs `PM10` vs `PM2.5`), link para `pm25.html` e mapa OpenWeather/OMS. |
| Visualização científica com zoom, lacunas, distribuição e horizontes | `index.html#dados`, `assets/scientific-charts.js` | 4 abas interactivas sobre CSV/JSON reais, brush zoom, overlay meteo, histograma, sazonalidade e Bruto vs Preparado. |
| Demonstração dinâmica do dataset multivariado + app | `index.html#dataset-multivariado`, `assets/dataset-demo.js` | Simulador na origem `t`, 39 atributos filtráveis, matriz «3 Horizontes ≠ 3 Modelos» e link directo para a aplicação. |
| Evolução: Combinado vs. Entregue (padrão BuraqueiraBench) | `index.html#evolucao`, `assets/portal-tabs.js` | Tabela filtrável com 9 etapas/marcos, evidências verificáveis, estados reais e pendências explícitas. |
| Trabalhos relacionados em Tabela A (turma) e Tabela B (literatura) | `index.html#trabalhos-relacionados` | Tabela A (9 projectos LIAA) e Tabela B (5 artigos com DOI verificado + `Não informada` onde aplicável). |
| Roteiro, storyboard e vídeo integrado | `index.html#video`, `docs/ROTEIRO-STORYBOARD-VIDEO.md` | Leitor v1 (2:25, VTT, 8 capítulos) integrado + roteiro e storyboard de 9 cenas (2:45) documentados. |
| Integridade científica e GitHub Pages | Todo o repositório | Zero dependências externas, zero previsões fictícias, `metodo.html` e `pm25.html` preservados sem regressões. |

---

## 5. Lista de pendências reais e justificações

1. **Execução da baseline de persistência, Random Forest e LSTM (Etapas 5–8):** Nenhum script de treino ou ficheiro de pesos/métricas existe neste repositório institucional; conforme a regra de não inventar resultados, todas as abordagens de modelação permanecem explicitamente marcadas como *Planeadas*.
2. **Gravação da Versão 2 do vídeo com captura ao vivo da aplicação:** Exige gravação de ecrã e locução humana ou síntese revista palavra a palavra sobre os resultados finais; a v1 (2:25) continua activa enquanto a v2 está especificada em `docs/ROTEIRO-STORYBOARD-VIDEO.md`.
3. **Demonstração ao vivo do construtor multivariado em aula e relato de uso de modelos de IA:** Actividades presenciais/académicas do autor pendentes conforme `jeorgel-pm25.html`.
4. **Validação cruzada com OpenAQ (Lubango) e empacotamento Docker da aplicação:** Propostas de evolução sugeridas pelo professor para o repositório separado da aplicação.
5. **Publicação em produção (`git commit` / `git push`):** Não executada automaticamente para respeitar a restrição de não publicar sem autorização explícita.
