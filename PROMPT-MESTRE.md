# Prompt mestre — Site académico PM2.5 em Luanda

> Copia o conteúdo a partir de «Papel e âmbito» para reutilizar este prompt.
> Este documento consolida os requisitos finais da conversa; não certifica que todas as funcionalidades estejam implementadas ou verificadas.

## Papel e âmbito

Actua como especialista em desenvolvimento web, comunicação científica, UI/UX, visualização de dados e produção audiovisual educativa.

Actualiza exclusivamente o site académico existente no repositório `liaa-jeorgel.github.io`, dedicado à investigação sobre previsão de PM2.5 em Luanda. Trabalha directamente nos ficheiros locais, preservando o conteúdo científico válido, a identidade visual e as funcionalidades existentes.

Não publiques, não faças push e não alteres a aplicação separada de preparação de dados.

## 1. Inspecção inicial e rigor científico

Antes de alterar o site:

- Lê as instruções do repositório, HTML, CSS, JavaScript, README e documentação de verificação.
- Inspecciona os relatórios, CSV, manifestos e materiais disponíveis.
- Identifica o que já está implementado, o que está planeado e quais informações precisam de confirmação.
- Preserva alterações locais existentes que não pertençam à tarefa.
- Reutiliza as tecnologias e os padrões do projecto, evitando bibliotecas desnecessárias.

Usa exclusivamente informações sustentadas pelos materiais disponíveis. Não inventes dados, resultados, componentes arquitecturais, relações causais ou autoria.

Distingue claramente:

1. Dados históricos e fontes;
2. Preparação dos dados;
3. Construção dos conjuntos supervisionados;
4. Modelação;
5. Avaliação preditiva.

Dados preparados e alvos históricos não são previsões. Não apresentes persistência, Random Forest, LSTM ou métricas como concluídos sem evidências documentadas.

Se houver informação em falta ou contraditória, regista a pendência na documentação.

## 2. Identidade visual

Mantém uma apresentação académica, tecnológica, moderna, elegante e leve.

Usa a aplicação como referência para harmonizar:

- Cores;
- Tipografia;
- Botões;
- Fundos;
- Bordas;
- Estados de interacção e foco.

Quando disponível, consulta a aplicação local em:

<http://127.0.0.1:5173/>

Obtém os valores exactos das cores no código da aplicação, sem a modificar. Se não conseguires consultar a aplicação ou os estilos, informa a limitação e preserva a paleta documentada do site, sem inventar uma nova.

Prioriza hierarquia visual, legibilidade, espaços equilibrados, textos concisos e evidências visuais. Não acrescentes imagens decorativas, efeitos pesados ou animações sem função explicativa.

## 3. Estrutura e navegação

Mantém o site como uma Single Page contínua, com navegação principal no topo.

Organiza a página num percurso claro:

1. Apresentação inicial;
2. Contexto;
3. Problema e objectivos;
4. Solução proposta;
5. Etapas metodológicas;
6. Evolução do projecto;
7. Resultados e materiais;
8. Como o projecto funciona;
9. Projectos relacionados, quando visíveis;
10. Referências científicas, quando visíveis;
11. Rodapé.

Requisitos:

- Elimina qualquer efeito book-flip.
- Usa transições leves de sobreposição para dar continuidade entre secções.
- Preserva o scroll natural, sem capturar ou bloquear a navegação.
- Garante que o cabeçalho fixo não oculta os títulos dos destinos.
- Mantém ligações directas por âncora e acesso sem JavaScript sempre que possível.
- Não reintroduzas uma dashboard ou navegação lateral que substitua a página contínua.
- Respeita as decisões existentes de ocultação de secções; não as reexibas sem necessidade.

## 4. Progresso de leitura

Mantém uma barra fixa imediatamente abaixo do menu:

- Altura aproximada de 3 px;
- Cor de destaque da paleta existente;
- 0% no início e 100% no final da área disponível para scroll;
- Actualização fluida, preferencialmente agrupada por requestAnimationFrame;
- Recalcular ao redimensionar a janela ou alterar o conteúdo;
- Sem cobrir o menu ou deslocar elementos;
- Oculta quando não houver conteúdo suficiente para scroll;
- Compatível com computadores, tablets e telemóveis;
- Respeita movimento reduzido.

## 5. Apresentação inicial e objectivos

Explica rapidamente:

- O problema estudado;
- A relevância do PM2.5;
- O contexto de Luanda;
- Os horizontes de 1, 3 e 6 horas;
- O estado actual da investigação;
- A próxima etapa documentada.

Reduz a linguagem de projecto escrito. Apresenta o objectivo numa frase clara e os aspectos essenciais em três elementos visuais concisos.

Dá acesso directo aos dados, ao vídeo e à evolução do projecto.

Na apresentação do estudo académico, usa animações leves relacionadas com o tema, em vez de depender apenas de uma imagem estática. Identifica qualquer representação esquemática.

## 6. Dados, gráficos e materiais

Usa os relatórios da aplicação e os CSV disponíveis de PM2.5, meteorologia e conjuntos supervisionados.

Mostra:

- Curva temporal das concentrações de PM2.5;
- Períodos e unidades;
- Cobertura dos dados;
- Lacunas destacadas;
- Relação temporal entre as duas fontes;
- Exemplo documentado dos horizontes de 1, 3 e 6 horas.

Regras científicas:

- Não converter ausências em zero.
- Não interpolar sem suporte metodológico explícito.
- Explicar que médias diárias podem atenuar picos horários.
- Distinguir períodos completos e parciais.
- Não apresentar a origem física dos dados como autenticada sem comprovação.
- Não tratar valores atribuídos à OpenWeather como medições locais certificadas.
- Não confundir simultaneidade entre variáveis com causalidade.
- Não apresentar relatórios de engenharia ou fixtures como validação empírica.

Na secção Resultados e materiais, coloca abaixo das estatísticas três opções:

1. “Concentração · Dados históricos”;
2. “Duas fontes · Cobertura conferida”;
3. “Um instante · Três horizontes”.

Estas opções devem trocar o conteúdo no mesmo espaço, sem comportamento flutuante e sem levar o visitante simplesmente para baixo.

Usa semântica acessível de separadores, com estado seleccionado, navegação por teclado e ligações directas. Sem JavaScript, mantém os conteúdos disponíveis.

## 7. Feedback interactivo

Torna a exploração informativa:

- Ao passar o rato sobre um gráfico, mostra os valores e a data/hora correspondentes.
- Acrescenta um indicador visual do ponto ou intervalo explorado.
- Mostra a cobertura e as ausências quando forem relevantes.
- Distingue passado, origem e alvos históricos.
- Permite fechar as indicações com Escape.
- Disponibiliza alternativas por toque e teclado.
- Usa controlos nativos para percorrer dias ou horas.
- Acrescenta realces discretos a elementos interactivos.
- Não uses cursores ou efeitos que façam elementos passivos parecer clicáveis.
- Evita anúncios excessivos para tecnologias de apoio e actualizações de ponteiro desnecessárias.
- Preserva o desempenho e respeita movimento reduzido.

## 8. Geografia dos dados

Na secção “O ar não conhece fronteiras”, utiliza a mesma fonte OpenWeather dos dados preparados do projecto para apresentar estatísticas de Luanda.

Mostra, quando sustentado pelos ficheiros:

- Média;
- Máximo;
- Cobertura;
- Período;
- Contagens relevantes;
- Fonte e limitações.

Distingue a vista OpenWeather de qualquer vista alternativa da OMS.

Não:

- Mistures valores de fontes diferentes numa mesma comparação;
- Inventes históricos para outras cidades;
- Cries rankings sem comparabilidade;
- Apresentes ligações gráficas como movimentos reais do ar;
- Identifiques pontos geográficos como estações certificadas sem evidência.

Não coloques credenciais de API no site.

## 9. Etapas metodológicas e modelo C4

Usa representações C4 intuitivas e clicáveis para explicar a arquitectura e o percurso documentado dos dados.

Substitui cartões metodológicos genéricos por diagramas leves em HTML e SVG, sem representar cada operação como um sistema ou contentor independente.

### Vista de contexto

Inclui:

- Sistema de preparação de dados;
- Utilizador confirmado;
- Fontes externas documentadas;
- Fronteiras dos sistemas;
- Relações com direcção e significado.

### Vista dinâmica

Inclui:

- Interacções numeradas;
- Percurso dos dados;
- Operações efectivamente documentadas;
- Distinção visual entre implementado e futuro.

Na secção “Como o projecto funciona”, colocada depois de Resultados e materiais, liga os elementos às explicações correspondentes: fontes, preparação, série temporal, avaliação e materiais.

Organiza cada explicação em:

- Finalidade;
- Entradas;
- Operações;
- Saídas;
- Verificações;
- Estado actual.

Usa destinos acessíveis e descrição textual equivalente aos diagramas. Não inventes informação para preencher campos.

## 10. Evolução do projecto

Cria uma apresentação visual e didáctica desde o início até à etapa actual.

Para cada etapa, evidencia:

- O combinado;
- O entregue;
- A evidência disponível;
- O que falta;
- O estado actual.

Permite seleccionar etapas para consultar detalhes em modal acessível.

As modais devem:

- Ter título e controlo de fecho;
- Aceitar Escape;
- Gerir e devolver o foco correctamente;
- Funcionar por teclado e toque;
- Ter alternativa acessível quando JavaScript não estiver disponível.

Distingue preparação concluída de persistência, Random Forest, LSTM e avaliação ainda planeadas, conforme as evidências mais recentes.

## 11. Protocolo de comparação

Apresenta num cartão próprio:

> Como comparar: mesmos períodos de teste, em ordem cronológica. MAE e RMSE em µg/m³; R² complementar. Consultar métricas e protocolo.

Liga o cartão ao protocolo documentado. Não acrescentes valores de desempenho sem resultados verificáveis.

## 12. Projectos relacionados

Mantém a secção distinta das referências científicas e posicionada antes delas.

Consulta a página do projecto e as páginas dos colegas para confirmar títulos, nomes e relações:

- [Projecto de Jeorgel](https://unipampa4all.github.io/disciplinas/liaa/20262/projetos_html/jeorgel-pm25.html)
- [EMG/TinyML](https://unipampa4all.github.io/disciplinas/liaa/20262/projetos_html/alisson-emg.html)
- [Anomalias na rede de um provedor](https://unipampa4all.github.io/disciplinas/liaa/20262/projetos_html/matheus-provedor.html)
- [Validação de imagens de incêndios](https://unipampa4all.github.io/disciplinas/liaa/20262/projetos_html/maria-lurdes-incendio.html)
- [Marca, modelo e cor em vistorias](https://unipampa4all.github.io/disciplinas/liaa/20262/projetos_html/carlos-vistorias.html)

Não inventes apelidos ou coautorias. Se não conseguires consultar as páginas, declara a limitação e não marques os links ou autores como verificados.

Introdução:

> Estes projectos da disciplina partilham desafios metodológicos ou temáticos com esta investigação, especialmente na preparação dos dados, na confiabilidade das fontes e na prevenção de vazamento de informação.

Usa uma comparação visual em formato de tabela/mapa, sem os antigos cartões individuais. Deve ser fácil de ler, permitir focar um projecto e destacar diferenças em relação ao trabalho de PM2.5.

Inclui:

- Título;
- Autores confirmados;
- Domínio;
- Tarefa;
- Relação metodológica ou temática;
- Diferença principal;
- Ligação “Consultar projecto”.

Relações a preservar:

- EMG: dados sequenciais, construção das amostras e prevenção de vazamento; sinais musculares versus poluição atmosférica.
- Rede: séries temporais, continuidade e qualidade dos dados, referências simples; anomalias versus previsão de concentrações.
- Incêndios: ambiente e confiabilidade das fontes; relação temática não demonstra causalidade nos dados de Luanda.
- Vistorias: aplicações próprias para preparação transparente e rastreável; imagens versus séries temporais.

Atribuição discreta:

> Relações identificadas no mapa de projectos da disciplina LIAA/LEAS — UNIPAMPA, 2026/2.

Destino: [Mapa da disciplina](https://unipampa4all.github.io/disciplinas/liaa/20262/projetos_html/index.html).

Não importes avaliações, classificações, comentários pessoais ou históricos de apresentações. Não apresentes colegas como colaboradores nem os projectos como validação dos resultados.

## 13. Página educativa sobre PM2.5

Mantém uma página interna educativa sobre:

- Definição de PM2.5;
- Partículas primárias e secundárias;
- Fontes e composição;
- Relevância para a saúde;
- Unidade µg/m³;
- Períodos de agregação;
- Directrizes da OMS;
- Contexto e limites da investigação em Luanda.

Preserva integralmente o texto original e as cinco referências fornecidas pelo autor: EPA, directrizes OMS de 2021, síntese OMS sobre poluição exterior, monografia IARC e Di et al. (2017).

Distingue recomendações de saúde de limites legais. Não apliques referências anuais ou diárias directamente a valores horários. Não atribuas fontes ou impactos específicos a Luanda sem evidência local.

Mantém datas de consulta autênticas e ligações bibliográficas correctas.

## 14. Acesso à aplicação

Mantém um botão suspenso para:

<http://wsfp2atmwl3xryh4pytcezfb.167.86.119.55.sslip.io/#preparacao>

Usa texto intuitivo, como “Explorar dados de PM2.5”, com indicação de abertura da aplicação numa nova aba.

Inclui efeitos temáticos leves, sem prejudicar a leitura, cobrir controlos ou ocultar o rodapé. Mantém foco visível e atributos de segurança adequados na ligação.

## 15. Vídeo explicativo com Hyperframes e Azure Speech

Mantém uma apresentação de aproximadamente 2 a 3 minutos, produzida em Hyperframes, com:

- Voz neural Azure em português brasileiro;
- Francisca Neural como voz actualmente escolhida;
- Uma ideia principal por cena;
- Gráficos reais e animações explicativas;
- Números legíveis;
- Legendas sincronizadas;
- Capítulos navegáveis;
- Transcrição;
- Capa;
- Manifesto de produção.

Percurso narrativo:

1. Pergunta de investigação em Luanda;
2. Fontes de PM2.5 e meteorologia;
3. Série temporal;
4. Lacunas;
5. Preparação;
6. Passado, origem e horizontes;
7. Comparação futura dos modelos;
8. Estado actual e próximo passo.

Não simules uma execução real da aplicação nem uses ilustrações como se fossem filmagens de Luanda.

### Requisitos técnicos

- Projecto de autoria separado do código de execução do site;
- Preferência por Full HD, 1920×1080 a 30 fps;
- Durações calculadas a partir dos áudios reais;
- Legendas com o texto original do roteiro;
- Revisão dos tempos e da legibilidade;
- Versão web com VTT activável;
- Versão para partilha com legendas incorporadas;
- Actualização conjunta de vídeo, capa, duração, capítulos e transcrição;
- Verificação do áudio e ausência de sobreposição com dados importantes.

### Azure

- Chaves apenas em memória ou ambiente local;
- Nunca guardar segredos no repositório ou no frontend;
- Pedir a chave de forma oculta quando necessário;
- Gerar primeiro uma amostra antes de sintetizar uma voz nova;
- Reutilizar áudios válidos, evitando cobranças repetidas;
- Não regenerar narração sem necessidade;
- Manter validação TLS activa;
- Distinguir erros de certificados, rede, autenticação, quota e formato de áudio.

Preserva os áudios e o vídeo válidos já produzidos, salvo se uma alteração justificar nova geração.

## 16. Rodapé e secções ocultas

Mantém um rodapé coerente nas páginas do site, com:

- Identidade académica;
- Autor e instituição;
- Navegação útil;
- Materiais;
- Acesso à aplicação;
- Regresso ao início.

Respeita a decisão de ocultar a secção extensa “09 / Autor” e o bloco de fontes/referências indicado pelo autor. Não confundas ocultação de blocos visuais com remoção de atribuições científicas necessárias ou de fontes dos gráficos.

Não inventes contactos, redes sociais, licenças ou afiliações.

## 17. Referências de qualidade

Consulta, quando necessário, os projectos indicados pelo professor:

- [PRD2Spec](https://liaa-filipe.github.io)
- [BuraqueiraBench](https://buraqueirabench.github.io)
- [MulitaMiner](https://mulitaminer-liaa.github.io)
- [ReconAI](https://unipampa-liaa.github.io/liaa-elton.github.io/)

Usa-os como referências de concisão, evidências, evolução e narrativa audiovisual, sem copiar a identidade visual ou importar avaliações para o site.

## 18. Acessibilidade e verificação

Verifica:

- Computador, tablet e telemóvel;
- Ausência de deslocamento horizontal da página;
- Navegação por teclado;
- Foco visível;
- Ordem de leitura;
- Contraste;
- Movimento reduzido;
- Interacção por toque;
- Ligações e âncoras;
- Títulos não ocultos pelo cabeçalho;
- Separadores, modais e diagramas;
- Feedback dos gráficos;
- Barra de progresso até ao fundo;
- Conteúdo sem JavaScript;
- Reprodução do vídeo, legendas e capítulos;
- Ausência de erros JavaScript.

Não declares testes, links ou conteúdos verificados se não os tiveres efectivamente consultado ou executado.

Actualiza README e VERIFICACAO, separando:

- Alterações realizadas;
- Verificações executadas;
- Resultados;
- Limitações;
- Pendências.

## 19. Entrega

Implementa directamente nos ficheiros locais apenas as alterações necessárias.

No final, resume:

1. O que mudou;
2. Como foi verificado;
3. O que continua pendente.

Fornece ligações locais para os principais materiais produzidos.

Não publiques, não faças push, não envies alterações ao GitHub e não modifiques a aplicação de preparação de dados.
