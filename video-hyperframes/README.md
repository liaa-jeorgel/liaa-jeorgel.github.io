# PM2.5 em Luanda — nova versão Hyperframes

Estado: narração Azure Speech pt-BR gerada e montagem com durações reais. Consulte REVIEW.md para as verificações e limitações da versão final.

8 cenas, 1920×1080. Duração real da montagem: ~2min25s. Roteiro em português brasileiro no storyboard.json. Sem filmagens de Luanda ou gravação real da aplicação: gráficos reais dos derivados do repositório e operações ilustradas, sem inventar resultados preditivos.

## Azure Speech

1. Entrar em https://portal.azure.com com a assinatura pretendida.
2. Criar um recurso Speech (Fala), seleccionar assinatura, grupo, região e preço. Conferir o plano/quota exibidos antes da criação. Não é necessário criar voz personalizada.
3. No recurso, consultar Chaves e Ponto de Extremidade e anotar a região. Não enviar a chave por chat nem a guardar neste repositório.
4. No terminal, na raiz do repositório, executar primeiro uma amostra:

```
python3 scripts/narrate_azure.py --configure --sample
```

A chave é pedida de forma oculta e não é guardada. Opção inicial: pt-BR-FranciscaNeural, sujeita à disponibilidade no recurso. Escolha outra com --voice; experimente as vozes na galeria Speech Studio antes de sintetizar o filme inteiro. Cada síntese pode consumir quota/créditos da assinatura. O script envia apenas o texto narrativo ao Azure, não CSV ou chaves para o site.

Após ouvir/aprovar a amostra:

```
python3 scripts/narrate_azure.py --configure
python3 scripts/build_hyperframes.py
```

WAVs existentes são reutilizados: para trocar voz, mover os WAVs anteriores para fora de assets antes de gerar. Não há tentativas automáticas nem repetição silenciosa de pedidos cobrados. Credenciais também podem ser fornecidas por SPEECH_KEY e SPEECH_REGION no ambiente.

## Hyperframes

CLI verificado: 0.9.100. Instalar as skills oficiais conforme https://hyperframes.heygen.com/quickstart. Na pasta deste projecto, usar o launcher dessas skills com os comandos preview, check --json e render (consultar --help na versão instalada). A composição tem uma cena por subcomposição e timelines pausadas GSAP. Nenhuma dependência foi adicionada ao site. GSAP 3.14.2 é incluído apenas nesta pasta de autoria, com aviso de licença no próprio arquivo.

Antes de substituir o MP4 público: rever vozes/pronúncia, duração real, legendas sincronizadas, cenas, erros de layout, resolução e áudio final. Actualizar também VTT, capítulos, transcrição e duração exibida no site; os tempos antigos não servem para esta versão. Não publicar automaticamente.

Fontes: https://learn.microsoft.com/pt-br/azure/ai-services/speech-service/get-started-text-to-speech e documentação oficial do Hyperframes. A síntese dos oito WAV foi executada pelo autor no Terminal; o processo de montagem não reutiliza nem guarda a chave.

### Se a ligação falhar no Mac

O script acrescenta os certificados públicos dos porta-chaves do sistema ao contexto SSL do Python, sem desactivar a validação TLS. Distingue falhas de certificado, rede, autenticação e formato WAV. Uma falha TLS ocorre antes de autenticar a chave; HTTP 401 indica que é necessário conferir chave/região. Se falhar, comunique apenas o diagnóstico, nunca a chave. Não é necessário regenerar a chave por uma falha de certificados.

## Legendas e variantes de entrega

`caption_hyperframes.py` usa faster-whisper 1.2.1 (modelo base) localmente para alinhar as palavras do áudio ao texto original. Dependências de autoria instaladas num ambiente temporário, sem dependências novas no site. A primeira execução descarrega o modelo; a gravação não é enviada ao serviço de modelos. Tempos e reconhecimento intermédios ficam na pasta ignorada `.hyperframes/alignment`. Instalar `faster-whisper` num ambiente Python separado e executar o script, seguido de `build_hyperframes.py`. Não reescrever as legendas com transcrições automáticas: o texto final é o roteiro original.

`index.html`: prévia com legendas incorporadas na composição. `web.html`: mesma montagem sem a camada de legendas, para usar VTT no leitor nativo. `legendas.vtt`, `capitulos.vtt` e `transcricao.txt` derivam dos novos tempos; não usar os tempos do vídeo anterior. FFmpeg e ffprobe são necessários para renderizar/misturar. A edição para partilhar pode incorporar as legendas com FFmpeg após a exportação web. Revisão humana de pronúncia e sincronização palavra a palavra continua recomendada.
