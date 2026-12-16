/* Fluxograma interactivo de 9 etapas metodológicas com detalhe imediato e navegação suave. */
(() => {
  const section = document.querySelector('#pipeline');
  if (!section) return;

  const buttons = [...section.querySelectorAll('[data-pipeline-step]')];
  const inspector = section.querySelector('#pipeline-inspector');
  if (!buttons.length || !inspector) return;

  const STAGES = [
    {
      num: '01 / 09',
      title: 'Aquisição dos dados',
      group: 'Aplicação de preparação · Bloco C4 externo/entrada',
      state: 'Concluída',
      stateClass: 'complete',
      inputs: 'Históricos horários atribuídos à OpenWeather (Air Pollution API e Weather API).',
      process: 'Importação e registo de proveniência, hashes SHA-256 e metadados dos ficheiros originais.',
      outputs: 'Ficheiros brutos de PM2.5 (49.896 registos) e meteorologia (51.890 linhas).',
      evidence: 'Origem física declarada; sem autenticação instrumental local.',
      target: '#dados',
      targetLabel: 'Ver dados adquiridos ↓'
    },
    {
      num: '02 / 09',
      title: 'Auditoria e diagnóstico',
      group: 'Aplicação de preparação · Validação de qualidade',
      state: 'Concluída',
      stateClass: 'complete',
      inputs: 'Ficheiros brutos de poluição atmosférica e meteorologia.',
      process: 'Verificação de timestamps UTC, unidades (Kelvin→°C), duplicações (146 equivalentes), extremos IQR e 30 lacunas.',
      outputs: 'Diagnóstico transparente: 1.008 h ausentes, 0 nulos/negativos, 5.816 extremos IQR preservados.',
      evidence: 'Relatório PDF de preparação (12/12 verificações finais aprovadas).',
      target: '#dados',
      targetLabel: 'Explorar auditoria e lacunas ↓'
    },
    {
      num: '03 / 09',
      title: 'Limpeza e pré-processamento',
      group: 'Aplicação de preparação · Grade temporal UTC',
      state: 'Concluída',
      stateClass: 'complete',
      inputs: 'Observações validadas de PM2.5 e variáveis meteorológicas em UTC.',
      process: 'Construção da grade horária contínua inclusiva sem imputação nem remoção de picos reais.',
      outputs: 'Grade de 50.904 horas UTC (49.896 observadas + 1.008 posições NaN explícitas).',
      evidence: 'Comparação Bruto vs. Preparado: 0 valores alterados, 0 imputados.',
      target: '#dados',
      targetLabel: 'Comparar bruto vs. preparado ↓'
    },
    {
      num: '04 / 09',
      title: 'Construção da série temporal multivariada',
      group: 'Etapa actual · Consolidação e demonstração',
      state: 'Etapa actual',
      stateClass: 'current',
      inputs: 'Grade integrada UTC com PM2.5 e 5 variáveis meteorológicas (T, UR, Pressão, Vel. e Dir. vento).',
      process: 'Cálculo estritamente causal (< t) de 24 lags e 15 médias móveis (39 atributos) + alvos t+1, t+3 e t+6.',
      outputs: 'Três conjuntos independentes: 49.124 (1 h), 49.068 (3 h) e 48.984 (6 h) amostras elegíveis.',
      evidence: '240/240 verificações em 1.200 instantes (audit.json); rótulo engineering_fixture mantido.',
      target: '#dataset-multivariado',
      targetLabel: 'Abrir demonstração dinâmica ↓'
    },
    {
      num: '05 / 09',
      title: 'Baseline de persistência',
      group: 'Próxima etapa · Referência mínima',
      state: 'Planeada',
      stateClass: 'planned',
      inputs: 'Última concentração disponível antes do horizonte de previsão nos conjuntos elegíveis.',
      process: 'Repetição do valor observado mais recente como referência mínima a superar pelos modelos.',
      outputs: 'Previsões de referência para 1 h, 3 h e 6 h no mesmo conjunto de teste cronológico.',
      evidence: 'Protocolo definido; execução ainda pendente (sem métricas calculadas).',
      target: '#metodologia',
      targetLabel: 'Consultar desenho da comparação ↓'
    },
    {
      num: '06 / 09',
      title: 'Random Forest',
      group: 'Fase de modelação · Aprendizagem automática tabular',
      state: 'Planeada',
      stateClass: 'planned',
      inputs: 'Vectores tabulares dos 39 atributos históricos (lags e médias móveis) por horizonte.',
      process: 'Treino e afinação de ensemble de árvores de decisão sob separação estritamente cronológica.',
      outputs: 'Modelos Random Forest independentes para os horizontes de 1 h, 3 h e 6 h.',
      evidence: 'Abordagem especificada; treino e validação ainda não executados.',
      target: '#metodologia',
      targetLabel: 'Ver abordagem Random Forest ↓'
    },
    {
      num: '07 / 09',
      title: 'LSTM',
      group: 'Fase de modelação · Aprendizagem profunda sequencial',
      state: 'Planeada',
      stateClass: 'planned',
      inputs: 'Janelas temporais ordenadas (24 h anteriores) de PM2.5 e meteorologia sem vazamento.',
      process: 'Treino de rede recorrente Long Short-Term Memory para capturar dependências sequenciais não lineares.',
      outputs: 'Previsões de concentração de PM2.5 a 1 h, 3 h e 6 h nos mesmos períodos de teste.',
      evidence: 'Arquitectura planeada; treino e hiperparâmetros ainda por executar.',
      target: '#metodologia',
      targetLabel: 'Ver abordagem LSTM ↓'
    },
    {
      num: '08 / 09',
      title: 'Avaliação e comparação dos modelos',
      group: 'Fase de avaliação · Métricas físicas por horizonte',
      state: 'Planeada',
      stateClass: 'planned',
      inputs: 'Previsões da Persistência, Random Forest e LSTM nos mesmos períodos reservados de teste.',
      process: 'Cálculo de MAE e RMSE em µg/m³ (e R² complementar) por horizonte, sem métricas percentuais.',
      outputs: 'Matriz comparativa de desempenho real por horizonte (1 h, 3 h, 6 h) e regime de picos.',
      evidence: 'Protocolo fundamentado; matriz aguarda resultados após treino.',
      target: '#metodologia',
      targetLabel: 'Ver métricas e protocolo ↓'
    },
    {
      num: '09 / 09',
      title: 'Apresentação dos resultados',
      group: 'Comunicação científica e síntese final',
      state: 'Planeada',
      stateClass: 'planned',
      inputs: 'Métricas validadas, análise de erros em episódios de alta poluição e limitações empíricas.',
      process: 'Integração no portal científico, actualização da evolução do projecto e gravação final demonstrativa.',
      outputs: 'Relato científico completo, evidências comparativas e vídeo final sincronizado.',
      evidence: 'Portal reformulado preparado para receber resultados verificados quando concluídos.',
      target: '#evolucao',
      targetLabel: 'Ver evolução e pendências ↓'
    }
  ];

  const elNum = inspector.querySelector('[data-pi-num]');
  const elGroup = inspector.querySelector('[data-pi-group]');
  const elTitle = inspector.querySelector('[data-pi-title]');
  const elState = inspector.querySelector('[data-pi-state]');
  const elIn = inspector.querySelector('[data-pi-in]');
  const elProc = inspector.querySelector('[data-pi-proc]');
  const elOut = inspector.querySelector('[data-pi-out]');
  const elEv = inspector.querySelector('[data-pi-ev]');
  const elLink = inspector.querySelector('[data-pi-link]');

  let currentIndex = 3; // Etapa 4 (índice 3) é a etapa actual

  function render(index) {
    const stage = STAGES[index];
    if (!stage) return;
    currentIndex = index;
    buttons.forEach((btn, i) => {
      btn.setAttribute('aria-selected', String(i === index));
      btn.tabIndex = i === index ? 0 : -1;
    });
    elNum.textContent = stage.num;
    elGroup.textContent = stage.group;
    elTitle.textContent = stage.title;
    elState.textContent = stage.state;
    elState.className = `evo-badge ${stage.stateClass === 'complete' ? 'is-done' : stage.stateClass === 'current' ? 'is-current' : 'is-planned'}`;
    elIn.textContent = stage.inputs;
    elProc.textContent = stage.process;
    elOut.textContent = stage.outputs;
    elEv.textContent = stage.evidence;
    elLink.setAttribute('href', stage.target);
    elLink.textContent = stage.targetLabel;
  }

  buttons.forEach((btn, index) => {
    btn.addEventListener('click', () => {
      render(index);
      const targetId = btn.dataset.pipelineTarget;
      const targetEl = targetId ? document.querySelector(targetId) : null;
      if (targetEl) {
        targetEl.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
      }
    });
    btn.addEventListener('keydown', (event) => {
      let next;
      if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % buttons.length;
      else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index - 1 + buttons.length) % buttons.length;
      else if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = buttons.length - 1;
      if (next !== undefined) {
        event.preventDefault();
        render(next);
        buttons[next].focus();
      }
    });
  });

  render(currentIndex);
})();
