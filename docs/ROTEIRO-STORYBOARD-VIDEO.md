# Roteiro e Storyboard — Vídeo de Apresentação Científica (Versão 2 · Planeada)

> **Nota de transparência:** A versão 1 do vídeo (`assets/video/pm25-luanda.mp4`, 2:25, voz sintética Azure + Hyperframes) já está integrada e funcional no portal. Este documento define o **roteiro e storyboard da Versão 2 (2:45)**, concebido para incorporar gravação real da aplicação de preparação/dataset multivariado e corrigir a sincronização entre narração e imagens apontada na avaliação do professor (24/11/2026).

## Referências narrativas aplicadas
- **MulitaMiner**: abertura directa com o problema prático, números em destaque por cena, transições enxutas e explicação transparente de limitações.
- **BuraqueiraBench**: distinção nítida entre o combinado, o entregue e o pendente, sem inflacionar promessas.

## Especificação técnica prevista
- **Duração alvo:** 2 minutos e 45 segundos (165 segundos).
- **Resolução:** 1920 × 1080 (16:9), 30 fps.
- **Áudio:** narração contínua (preferencialmente voz do autor ou síntese validada palavra a palavra), normalizada a `-16 LUFS`.
- **Acessibilidade:** legendas sincronizadas em WebVTT (`pt`), marcadores de capítulos e contraste ≥ 4,5:1 em todos os rótulos sobre gráficos.

---

## Guião narrado completo (9 cenas)

### Cena 1 — Contextualização: Luanda (0:00 – 0:18 | 18 s)
> «Em Luanda, o crescimento urbano, o trânsito intenso, a poeira em suspensão e a combustão local alteram rapidamente a qualidade do ar. Mas, ao contrário de outras grandes cidades, faltam estações físicas contínuas para acompanhar o ar em tempo real.»

### Cena 2 — Problema: Exposição ao PM2.5 (0:18 – 0:35 | 17 s)
> «O foco desta investigação é o PM2.5 — partículas finas com até dois vírgula cinco micrómetros, dezenas de vezes menores que um fio de cabelo, capazes de penetrar nos alvéolos pulmonares. Nos registos históricos de 2020 a 2026, a série atinge picos horários de 568,32 microgramas por metro cúbico.»

### Cena 3 — Pergunta central (0:35 – 0:48 | 13 s)
> «A questão central é objectiva: com base apenas no histórico passado de poluição e meteorologia, é possível antecipar a concentração de PM2.5 em Luanda uma, três ou seis horas depois?»

### Cena 4 — Dados e auditoria da série temporal (0:48 – 1:08 | 20 s)
> «Reunimos históricos horários atribuídos à OpenWeather entre dezembro de 2020 e setembro de 2026. A grade horária em UTC soma 50.904 horas, com 49.896 observações válidas — 98,02 por cento de cobertura — e 1.008 horas ausentes distribuídas por 30 lacunas. Nenhuma ausência foi preenchida artificialmente.»

### Cena 5 — Metodologia: o pipeline em 9 etapas (1:08 – 1:25 | 17 s)
> «Para evitar uma caixa-preta, estruturámos um pipeline em nove etapas: aquisição, auditoria, pré-processamento na grade UTC e série multivariada formam o núcleo já concluído. Seguem-se a baseline de persistência, Random Forest, LSTM, avaliação comparativa e apresentação dos resultados.»

### Cena 6 — Demonstração dinâmica do dataset multivariado (1:25 – 1:52 | 27 s)
> «Na aplicação web do projecto, cada origem t constrói 39 atributos usando apenas valores estritamente anteriores a t: lags de uma, três, seis e vinte e quatro horas e médias móveis de PM2.5 e cinco variáveis meteorológicas. Assim nascem três conjuntos independentes, auditados em 240 verificações: 49.124 amostras para uma hora, 49.068 para três horas e 48.984 para seis horas.»

### Cena 7 — Abordagens de previsão: Persistência, Random Forest e LSTM (1:52 – 2:12 | 20 s)
> «Os três horizontes alimentam abordagens distintas: a Persistência repete a última leitura como referência mínima; o Random Forest lê o vector tabular de 39 atributos; e a LSTM processa a sequência ordenada de vinte e quatro horas. Todos serão medidos em MAE e RMSE, na própria unidade física do poluente.»

### Cena 8 — Evolução do projecto: entregue e pendente (2:12 – 2:30 | 18 s)
> «Hoje, as quatro primeiras etapas estão concluídas e assinadas com hash SHA-256 nos ficheiros de preparação. O treino e a comparação entre Persistência, Random Forest e LSTM são o próximo passo em curso — mantendo total transparência entre o combinado, o entregue e o pendente.»

### Cena 9 — Encerramento e relevância científica (2:30 – 2:45 | 15 s)
> «Ao combinar dados auditáveis, prevenção de vazamento temporal e modelos comparáveis, este projecto oferece uma base científica reproduzível para apoiar estudos futuros de qualidade do ar em contexto urbano angolano. Explore o portal interactivo e a aplicação.»

---

## Storyboard cena a cena

| Cena | Intervalo | Duração | Ideia principal | Legenda (WebVTT resumida) | Elementos visuais e números em destaque | Transição / Sincronização |
|---|---|---:|---|---|---|---|
| **01** | 0:00–0:18 | 18 s | Contexto urbano de Luanda | Luanda: trânsito, poeira e ausência de rede pública contínua de sensores. | Mapa focado em Angola/Luanda + selo `Luanda · Contexto urbano` + indicação `OMS V8.0: sem registo anual`. | Fade de abertura (0,4 s) · entrada de texto sincronizada à palavra «Luanda». |
| **02** | 0:18–0:35 | 17 s | O problema do PM2.5 | PM2.5 ≤ 2,5 µm entra nos pulmões; picos horários chegam a 568,32 µg/m³. | Animação de escala `Cabelo ~60 µm → PM10 → PM2.5` + contador estático `568,32 µg/m³` + limiar OMS `15 µg/m³`. | Corte limpo · zoom no círculo `PM2.5` exactamente aos 0:21. |
| **03** | 0:35–0:48 | 13 s | Pergunta de investigação | Podemos antecipar PM2.5 com 1 h, 3 h ou 6 h de antecedência? | Cartões `t+1 h`, `t+3 h`, `t+6 h` destacados em laranja `#f96501` sobre fundo escuro `#171d19`. | Slide lateral suave (0,3 s) · cada cartão acende quando a voz diz «uma», «três», «seis». |
| **04** | 0:48–1:08 | 20 s | Dados reais e lacunas | 49.896 obs. (98,02%); 1.008 h ausentes em 30 lacunas, sem imputação. | Gráfico da série temporal diária com zoom na maior lacuna (`120 h`) e destaque `NaN ≠ 0`. | Zoom temporal animado sobre 2025/04 (lacuna de 120 h) aos 0:58. |
| **05** | 1:08–1:25 | 17 s | Pipeline de 9 etapas | Etapas 1–4 concluídas; etapas 5–9 (modelos e avaliação) planeadas. | Diagrama das 9 etapas do portal: bloco 1 aceso a laranja (✓), bloco 2 tracejado (○). | Destaque sequencial 1→4 (0,5 s cada) sincronizado com a locução. |
| **06** | 1:25–1:52 | 27 s | Demo dinâmica do dataset | Apenas &lt; t entra nos 39 atributos: 49.124 (1 h), 49.068 (3 h) e 48.984 (6 h). | Gravação de ecrã da aplicação hospedada + sobreposição da barreira causal em `t` e exemplo real `02/12/2020 12h UTC`. | Corte directo para screencast da aplicação (1080p, cursor ampliado, sem caminhos locais). |
| **07** | 1:52–2:12 | 20 s | Persistência, RF e LSTM | Persistência (escalar), RF (vector ℝ³⁹) e LSTM (24×6) avaliados por MAE/RMSE. | Matriz visual «3 Horizontes ≠ 3 Modelos» + cartões `MAE` e `RMSE (µg/m³)` + selo `Planeado`. | Transição por deslize vertical (0,3 s) · realce por modelo em sincronia com a fala. |
| **08** | 2:12–2:30 | 18 s | Evolução transparente | Etapas 1–4 assinadas em SHA-256; modelação é o próximo passo. | Tabela «Combinado vs. Entregue» + selo `SHA-256 verificado` + marcação `Sem previsões fictícias`. | Cross-dissolve (0,3 s) · badge verde em `Concluídas` e tracejado em `Planeadas`. |
| **09** | 2:30–2:45 | 15 s | Encerramento e impacto | Ciência aberta e reproduzível para apoiar a qualidade do ar em Luanda. | Ecrã final limpo: `https://liaa-jeorgel.github.io/` · `Jeorgel Chitende · UNIPAMPA / PPGES / LIAA`. | Fade out suave de 0,6 s com legenda final mantida até 2:44. |
