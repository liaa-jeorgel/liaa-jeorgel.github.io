"""Extrai apenas metadados da conversa indicada por CODEX_THREAD_ID.
Não exporta mensagens, instruções, chaves ou identificadores de conta.
Requer zstd no PATH para arquivos comprimidos. Sem chamadas de rede.
"""
import os,json,csv,subprocess,shutil,collections,statistics,math,hashlib
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/metricas';OUT.mkdir(parents=True,exist_ok=True)
sid=os.environ.get('CODEX_THREAD_ID') or os.environ.get('CODEX_SESSION_ID')
if not sid:raise SystemExit('Identificador da conversa ausente no ambiente.')
events={};sources=[]
for folder in ['sessions','archived_sessions']:
 for p in (Path.home()/'.codex'/folder).rglob('*'+sid+'*'):
  if not p.is_file():continue
  raw=subprocess.check_output([shutil.which('zstd') or '/opt/homebrew/bin/zstd','-dc',str(p)]) if p.suffix=='.zst' else p.read_bytes()
  sources.append({'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'compressed':p.suffix=='.zst'})
  for line in raw.splitlines():
   try:j=json.loads(line)
   except (ValueError,UnicodeDecodeError):continue
   events[(j.get('timestamp'),j.get('ordinal'),j.get('type'))]=j
ordered=sorted(events.values(),key=lambda j:(j.get('timestamp',''),j.get('ordinal',0)))
starts=[j for j in ordered if j['type']=='event_msg' and j.get('payload',{}).get('type')=='task_started']
cutoff=starts[-1]['timestamp'] # Exclui o turno ainda em curso, que produz o relatório.
records={};ends={};contexts={};token_events=[];compactions=[];start_ids=set()
for j in ordered:
 if j['timestamp']>=cutoff:continue
 p=j.get('payload',{});kind=j['type']
 if kind=='token_usage_record':records[p['response_id']]={'timestamp':j['timestamp'],'turn_id':p['turn_id'],'usage':p['usage']}
 if kind=='turn_context':contexts[p.get('turn_id')]=p.get('model')
 if kind=='compacted':compactions.append(j['timestamp'])
 if kind=='event_msg':
  if p.get('type')=='task_started':start_ids.add(p.get('turn_id'))
  if p.get('type')=='task_complete':ends[p.get('turn_id')]={k:p.get(k) for k in ['duration_ms','time_to_first_token_ms']}
  if p.get('type')=='token_count' and p.get('info'):token_events.append({'timestamp':j['timestamp'],**p['info']})
keys=['input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens','total_tokens']
totals={k:sum(r['usage'].get(k,0) for r in records.values()) for k in keys}
last=token_events[-1];cumulative=last['total_token_usage'];turns=collections.defaultdict(list);days=collections.defaultdict(list)
local=lambda t:datetime.fromisoformat(t.replace('Z','+00:00')).astimezone(ZoneInfo('America/Sao_Paulo')).isoformat()
for r in records.values():turns[r['turn_id']].append(r);days[local(r['timestamp'])[:10]].append(r)
def write_csv(name,rows,fields):
 with (OUT/name).open('w',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
rows=[]
for i,(turn,rs) in enumerate(sorted(turns.items(),key=lambda kv:kv[1][0]['timestamp']),1):
 rows.append({'turno':i,'inicio_registos':local(rs[0]['timestamp']),'fim_registos':local(rs[-1]['timestamp']),'modelo_registado':contexts.get(turn) or 'nao_disponivel','respostas':len(rs),**{k:sum(r['usage'].get(k,0) for r in rs) for k in keys},'duracao_agente_ms':ends.get(turn,{}).get('duration_ms'),'ttft_turno_ms':ends.get(turn,{}).get('time_to_first_token_ms')})
write_csv('por-turno.csv',rows,list(rows[0]))
daily=[{'data':d,'respostas':len(rs),**{k:sum(r['usage'].get(k,0) for r in rs) for k in keys}} for d,rs in sorted(days.items())]
write_csv('por-dia.csv',daily,list(daily[0]))
def pct(xs,p):
 xs=sorted(xs);v=(len(xs)-1)*p;a=int(v);return xs[a]+(xs[min(a+1,len(xs)-1)]-xs[a])*(v-a)
durations=[e['duration_ms']/1000 for e in ends.values() if e.get('duration_ms') is not None];ttft=[e['time_to_first_token_ms']/1000 for e in ends.values() if e.get('time_to_first_token_ms') is not None]
inputs=[r['usage']['input_tokens'] for r in records.values()];windows=sorted({e['model_context_window'] for e in token_events if e.get('model_context_window')})
summary={'cutoff_exclusive':cutoff,'first_usage':min(r['timestamp'] for r in records.values()),'last_usage':max(r['timestamp'] for r in records.values()),'usage_records':len(records),'turns_with_usage':len(turns),'started_turns':len(start_ids),'completed_turns':len(ends),'compactions':len(compactions),'sum_unique_response_usage':totals,'last_cumulative_event':cumulative,'last_cumulative_timestamp':last['timestamp'],'difference_total_tokens':totals['total_tokens']-cumulative['total_tokens'],'models_recorded':dict(collections.Counter(v for v in contexts.values() if v)),'context_windows_reported':windows,'input_tokens_min':min(inputs),'input_tokens_max':max(inputs),'input_tokens_mean':statistics.mean(inputs),'agent_duration_sum_seconds':sum(durations),'agent_duration_median_seconds':statistics.median(durations),'ttft_count':len(ttft),'ttft_mean_seconds':statistics.mean(ttft),'ttft_p50_seconds':pct(ttft,.5),'ttft_p95_seconds':pct(ttft,.95),'ttft_p99_seconds':pct(ttft,.99),'ttft_min_seconds':min(ttft),'ttft_max_seconds':max(ttft),'source_fingerprints':sources}
(OUT/'resumo.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
fmt=lambda n:f'{n:,.0f}'.replace(',','.')
hours=sum(durations)/3600
report=f'''# Relatório de métricas do LLM — PM2.5 em Luanda

**Data:** 15 de dezembro de 2026. **Âmbito:** registos locais desta conversa do Codex, incluindo trabalho no site, vídeo e documentação. Não é uma medição de toda a aplicação ou de outras conversas.

## 1. Resultado e correcção do levantamento anterior

Foram recuperados metadados locais de utilização que não estavam presentes no texto da conversa. O relatório anterior descrevia essas métricas como indisponíveis; a leitura dos arquivos locais permitiu recuperar tokens por resposta, contexto reportado e tempos por turno. Custos facturados e tempo puro de inferência continuam indisponíveis.

**Corte:** {local(cutoff)} (exclusive). O turno que gera este relatório foi excluído para evitar uma contagem incompleta e auto-inclusão. Primeiro registo de utilização: {local(summary['first_usage'])}; último: {local(summary['last_usage'])}.

## 2. Tokens observados

| Categoria | Soma de respostas únicas | Último contador acumulado do cliente |
|---|---:|---:|
'''
for k,label in [('input_tokens','Entrada'),('cached_input_tokens','Entrada em cache, incluída na entrada'),('output_tokens','Saída'),('reasoning_output_tokens','Raciocínio reportado, não somado novamente'),('total_tokens','Total reportado')]:report+=f'| {label} | {fmt(totals[k])} | {fmt(cumulative.get(k,0))} |\n'
report+=f'''
- Respostas com `response_id` distinto: **{len(records)}**.
- Entrada sem cache, por subtracção: **{fmt(totals['input_tokens']-totals['cached_input_tokens'])} tokens**.
- Fracção da entrada reportada como cache: **{totals['cached_input_tokens']/totals['input_tokens']*100:.2f}%**.
- Os totais representam consumo agregado: o mesmo contexto pode ser processado em várias respostas; não são palavras únicas do projecto.

### Divergência entre os contadores

A soma por resposta excede o último contador acumulado em **{fmt(summary['difference_total_tokens'])} tokens**. Os registos não permitem atribuir com segurança a diferença a ramificações, revisões ou outros mecanismos internos. São apresentados os dois valores, sem somá-los nem declarar qualquer um como consumo facturado. O contador acumulado foi observado em {local(last['timestamp'])}; o fim do intervalo por resposta pode diferir.

## 3. Contexto e identificação do modelo

- Identificadores de modelo nos eventos `turn_context`: {', '.join(summary['models_recorded'])}.
- Estes são nomes declarados pelo cliente nos registos, não uma comprovação independente do modelo efectivamente servido em cada resposta.
- Janela reportada nos eventos de utilização: **{', '.join(fmt(w) for w in windows)} tokens**.
- Entrada por resposta: mínimo **{fmt(min(inputs))}**, média **{fmt(statistics.mean(inputs))}**, máximo **{fmt(max(inputs))} tokens**.
- Eventos explícitos de compactação encontrados: **{len(compactions)}**. Não se infere ausência de outras transformações internas.

A entrada por resposta é uma aproximação do volume processado, não uma leitura exacta da ocupação da janela (que também depende de saída reservada e contabilidade do serviço). Não é possível reconstituir a ocupação efectiva nem calcular perda de informação com estes metadados.

## 4. Tempos observados

| Indicador | Valor |
|---|---:|
| Turnos iniciados | {len(start_ids)} |
| Turnos concluídos com evento disponível | {len(ends)} |
| Turnos com utilização por resposta | {len(turns)} |
| Soma das durações dos turnos concluídos | {sum(durations):.2f} s ({hours:.2f} h) |
| Mediana da duração do turno | {statistics.median(durations):.2f} s |
| Turnos com TTFT reportado | {len(ttft)} |
| TTFT médio | {statistics.mean(ttft):.2f} s |
| TTFT p50 | {pct(ttft,.5):.2f} s |
| TTFT p95 | {pct(ttft,.95):.2f} s |
| TTFT p99 | {pct(ttft,.99):.2f} s |
| TTFT mínimo / máximo | {min(ttft):.2f} / {max(ttft):.2f} s |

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
'''
(OUT/'RELATORIO-METRICAS-LLM.md').write_text(report)
print(json.dumps({k:summary[k] for k in ['usage_records','sum_unique_response_usage','last_cumulative_event','difference_total_tokens','agent_duration_sum_seconds','ttft_p50_seconds','ttft_p95_seconds']},ensure_ascii=False))
