# Revisão da prévia — 26/11/2026

Hyperframes 0.9.100 executou check e snapshot. Primeira passagem: zero erros de lint, execução, layout e contraste; avisos de textos pequenos, pausas visuais e selecção GSAP vazia. Ajustes: textos auxiliares ampliados, selecções condicionais, indicadores de progresso por cena, gráficos ajustados ao espaço horizontal.

Inspeccionadas folhas de contacto antes e depois dos ajustes. Dados científicos vêm do audit.json e dos SVG locais; marcadores de horizontes preservam os valores dos dados históricos. Roteiro é pt-BR. Narração Azure não foi gerada: não existem recurso/credenciais configurados. Nenhuma qualidade vocal foi avaliada. Prévia usa durações estimadas.

Pendentes antes da versão pública: ouvir amostra e escolher voz; sintetizar; alinhar com durações reais; gerar/rever legendas e capítulos; exportar MP4 e verificar áudio/sincronia/reprodução móvel. Sem música/efeitos sonoros nesta prévia: decidir após ouvir a voz para não prejudicar a compreensão. Nenhuma filmagem, avatar ou captura real da aplicação foi adicionada. Nenhum vídeo do site foi substituído e nada foi publicado.

Segunda passagem de check: ok=true, zero erros e zero avisos de lint/runtime/layout/motion/contrast. Restam dois avisos de craft: filme sem som (esperado nesta prévia) e texto abaixo do limiar em elemento gráfico. A legibilidade final dos rótulos do gráfico, especialmente em telemóvel, precisa de revisão após a montagem narrada.

## Versão narrada — 26/11/2026

Autor gerou os oito WAV no Azure com Francisca Neural pt-BR após ouvir/aprovar a amostra. Duração recalculada: 145,4 s. Legendas: 34 intervalos alinhados por reconhecimento local Whisper ao roteiro original; texto preservado integralmente, tempos monotónicos e sem sobreposição, menor intervalo 1,3 s. Correspondência textual por cena de 98,1–100% após descartar tokens de duração nula do reconhecedor. Isto não substitui revisão humana palavra por palavra.

Check da composição narrada: ok=true; zero erros de lint/runtime/layout/motion/contrast/craft/audio. Um aviso de organização da timeline de legendas (34 clips) foi mantido: é uma camada única de legendas, não 34 cenas. Inspeccionadas folhas de beats, versão a 360 px e pontos da cena dos horizontes. Detectada e corrigida sobreposição de legendas com os valores dos alvos; segunda verificação sem sobreposições. Corrigido também o tema escuro dos SVG sobre fundo claro, fixando a paleta dos gráficos apenas na cópia de autoria. Dados originais intactos.

Não foi adicionada música para manter foco na explicação falada. A voz foi verificada pelo autor na amostra; o agente mede áudio e valida reprodução, mas não ouve nem atesta naturalidade/pronúncia. Filmagens de Luanda e gravação real da aplicação não fazem parte desta entrega. O ponto mais fraco continua a ser a escala dos rótulos dos gráficos num telemóvel: valores principais e legendas têm reforço textual, e a exploração detalhada fica no site. Nenhum resultado preditivo foi inventado.
