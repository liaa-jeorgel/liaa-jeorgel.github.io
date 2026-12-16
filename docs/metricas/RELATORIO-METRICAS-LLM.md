# Relatório de métricas do LLM — PM2.5 em Luanda

**Data:** 15 de dezembro de 2026. **Âmbito:** registos locais desta conversa do Codex, incluindo trabalho no site, vídeo e documentação. Não é uma medição de toda a aplicação ou de outras conversas.

## 1. Resultado e correcção do levantamento anterior

Foram recuperados metadados locais de utilização que não estavam presentes no texto da conversa. O relatório anterior descrevia essas métricas como indisponíveis; a leitura dos arquivos locais permitiu recuperar tokens por resposta, contexto reportado e tempos por turno. Custos facturados e tempo puro de inferência continuam indisponíveis.

**Corte:** 2026-12-15T13:35:29.199000-03:00 (exclusive). O turno que gera este relatório foi excluído para evitar uma contagem incompleta e auto-inclusão. Primeiro registo de utilização: 2026-11-10T11:29:51.971000-03:00; último: 2026-12-15T13:30:47.680000-03:00.

## 2. Tokens observados

| Categoria | Soma de respostas únicas | Último contador acumulado do cliente |
|---|---:|---:|
| Entrada | 126.334.604 | 125.283.383 |
| Entrada em cache, incluída na entrada | 123.776.852 | 122.725.972 |
| Saída | 420.755 | 412.047 |
| Raciocínio reportado, não somado novamente | 99.438 | 99.438 |
| Total reportado | 126.755.359 | 125.695.430 |

- Respostas com `response_id` distinto: **585**.
- Entrada sem cache, por subtracção: **2.557.752 tokens**.
- Fracção da entrada reportada como cache: **97.98%**.
- Os totais representam consumo agregado: o mesmo contexto pode ser processado em várias respostas; não são palavras únicas do projecto.

### Divergência entre os contadores

A soma por resposta excede o último contador acumulado em **1.059.929 tokens**. Os registos não permitem atribuir com segurança a diferença a ramificações, revisões ou outros mecanismos internos. São apresentados os dois valores, sem somá-los nem declarar qualquer um como consumo facturado. O contador acumulado foi observado em 2026-12-15T13:30:47.680000-03:00; o fim do intervalo por resposta pode diferir.

## 3. Contexto e identificação do modelo

- Identificadores de modelo nos eventos `turn_context`: gpt-6.1-sol.
- Estes são nomes declarados pelo cliente nos registos, não uma comprovação independente do modelo efectivamente servido em cada resposta.
- Janela reportada nos eventos de utilização: **475.000 tokens**.
- Entrada por resposta: mínimo **18.685**, média **215.957**, máximo **450.465 tokens**.
- Eventos explícitos de compactação encontrados: **2**. Não se infere ausência de outras transformações internas.

A entrada por resposta é uma aproximação do volume processado, não uma leitura exacta da ocupação da janela (que também depende de saída reservada e contabilidade do serviço). Não é possível reconstituir a ocupação efectiva nem calcular perda de informação com estes metadados.

## 4. Tempos observados

| Indicador | Valor |
|---|---:|
| Turnos iniciados | 65 |
| Turnos concluídos com evento disponível | 64 |
| Turnos com utilização por resposta | 65 |
| Soma das durações dos turnos concluídos | 12500.91 s (3.47 h) |
| Mediana da duração do turno | 76.24 s |
| Turnos com TTFT reportado | 64 |
| TTFT médio | 10.89 s |
| TTFT p50 | 3.29 s |
| TTFT p95 | 48.27 s |
| TTFT p99 | 128.83 s |
| TTFT mínimo / máximo | 1.19 / 189.44 s |

A duração vem de `task_complete.duration_ms`: é tempo do turno do agente e pode incluir ferramentas, verificações e esperas. **Não é tempo puro do LLM nem tempo de trabalho humano.** Turnos interrompidos/sem conclusão não entram nessa soma. Não se transforma a diferença entre turnos iniciados e concluídos em taxa de falha.

TTFT vem de `task_complete.time_to_first_token_ms` e é apresentado como indicador registado pelo cliente ao nível do turno; não como latência de todos os pedidos internos. Percentis calculados por interpolação linear sobre a amostra disponível. Não foi calculado tokens/segundo dividindo a saída pelo tempo do agente, pois isso misturaria inferência com ferramentas.

## 5. Métricas que continuam indisponíveis

- Custo monetário efectivo por resposta ou acumulado; créditos facturados e descontos do plano.
- Tempo isolado de inferência, latência entre tokens e velocidade real de geração.
- Latência por pedido interno, tempo de fila e tempo de rede separados.
- Número auditável de falhas, novas tentativas e pedidos não registados.
- Taxas de acerto, alucinação, cumprimento de requisitos e retrabalho avaliadas com protocolo padronizado.
- Consumo de outras conversas, aplicação, Azure Speech ou serviços de vídeo.

Não foram aplicados preços públicos de API a uma conversa de subscrição: essa multiplicação não comprovaria o custo real. Qualquer simulação futura deve ser identificada como simulação, com modelo, tabela e data.

## 6. Método, privacidade e limites

1. Localização de arquivos cujo nome corresponde ao identificador desta conversa; sem pesquisa nos conteúdos de outras conversas.
2. Leitura do arquivo JSONL e do arquivo Zstandard correspondente, quando presentes.
3. Deduplicação de eventos por timestamp, ordinal e tipo; utilização por resposta deduplicada por `response_id`.
4. Contagem baseada em `token_usage_record.usage`; eventos `token_count` não foram somados novamente.
5. Tempos obtidos de eventos de conclusão distintos por turno.
6. Exportação apenas de métricas agregadas, datas e índices de turno, sem prompts, respostas, instruções internas, credenciais ou identificadores de conta.

Esta é telemetria do cliente recuperada localmente, não um extracto de facturação certificado. A diferença entre contadores impede afirmar um único total reconciliado. Não há comparação controlada entre modelos nem avaliação causal de eficiência. Os arquivos de origem podem crescer durante a conversa; a exportação representa o corte declarado.

## 7. Ficheiros e reprodução

- [Resumo estruturado](resumo.json)
- [Histórico por turno](por-turno.csv)
- [Histórico diário](por-dia.csv)
- Script: `scripts/report_llm_metrics.py`, executado no ambiente desta conversa com `CODEX_THREAD_ID` definido. Precisa de `zstd` para ler arquivos comprimidos.

Executar novamente produz outro corte e substitui esta exportação. Dados locais não foram publicados e o site não foi alterado.
