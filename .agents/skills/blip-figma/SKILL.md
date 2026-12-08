---
name: blip-figma
description: Analisar Figmas de jornadas conversacionais em modo somente leitura e converter quadrantes, mensagens e conexões em especificação e JSON Blip com roteador e sub-bots. Use para mapear ou implementar um chatbot a partir de Figma; não para gerar front-end visual.
---

# Figma para Blip

Neste projeto, o Figma é fonte de consulta: não editar, comentar, mover, duplicar nós nem alterar visibilidade. Criar a skill, a especificação ou JSON local não autoriza criar/publicar bots ou disparar mensagens. Continue somente no escopo já autorizado pelo usuário.

## Arquitetura definida pelo usuário

Sempre modelar **um roteador com sub-bots**. Cada quadrante funcional corresponde a um sub-bot, com fluxo e identidade próprios; não achatar tudo em um único Builder nem converter cada quadrante em `subflow:`. Roteador, sub-bot, subfluxo do Builder e WhatsApp Flow são objetos diferentes.

## Ler e compreender

1. Identifique `fileKey`, página/node e escopo da solicitação. Teste o plugin em leitura. Uma falha de permissão não prova que todos os modos de acesso exigem editor; reporte o resultado concreto. Em erro de acesso/limite, use `whoami` conforme a ferramenta; não faça retries repetidos. Se o usuário exigir plugin, não substitua silenciosamente por navegador.
2. Obtenha um inventário compacto de regiões/IDs e screenshots dos quadrantes. Leia [o procedimento](../../../knowledge/guides/figma-to-blip.md) para geometria, conexões e extração econômica. Antes de `use_figma`, carregue `figma:figma-use`; antes de `get_design_context`, carregue `figma:figma-design-to-code`. Esta última fornece acesso ao design, não muda a entrega para React/HTML. Prefira consultas focadas de textos/estrutura para diagramas conversacionais.
3. Cruze textos reais (`characters`), instâncias, posições, visibilidade herdada, opacidade, recorte e screenshots. `visible:true`, nome da camada e ordem de filhos não comprovam conteúdo ativo nem ordem de execução. Elementos fora do quadrante ou versões desbotadas podem ser resíduos; registre a evidência sem apagá-los.
4. Siga setas ponta a ponta. Registre origem, opção/condição, destino, retorno e fonte. Cruzamento sem junção não é conexão. Distinga seta interna, referência “Ir para”, transferência entre serviços e seta de protótipo de interface. Referência sem destino comprovado permanece pendente.
5. Separe texto ao usuário, regra de negócio, observação, exemplo preenchido, formulário, integração, tracking e timer. Preços, prazos, janelas do WhatsApp e promessas no Figma são conteúdo fornecido, não validação legal/comercial nem comportamento já implementado. Consulte documentação atual quando for implementar dependências de plataforma.

## Especificar antes de gerar

Produza mapa do roteador/sub-bots, grafo de cada serviço, transições entre serviços, variáveis e seus escopos, integrações, formulários, eventos, timers e pendências. Cada regra deve apontar para página/node do Figma, evidência e estado de resolução. Use o contrato e os critérios do guia, sem misturar o material privado com exemplos genéricos.

Para timers, registre o marco inicial, intervalos relativos/absolutos, cancelamento ao responder, retomada e exclusão após transbordo/encerramento. Mensagem de reengajamento não é automaticamente um template aprovado nem um simples delay dentro de script.

Para transferências, use `blip-router`: resolva nome do serviço, ID técnico, identidade, dados necessários no destino e mecanismo real de contexto compartilhado. Não usar `$defaultOutput.stateId` para outro bot. Não assumir que a chave do roteador acessa recursos de todos os filhos.

Quando houver ambiguidade que altera comportamento, avance nas partes independentes e mantenha a ligação/regra bloqueada. Pergunte apenas o que o desenho, fontes e instruções existentes não resolvem. Não invente API, credencial, fila, valor de retorno, preço, horário ou classificação da integração.

## Gerar e validar quando solicitado

- Use `blip-builder` e `knowledge/guides/builder-json.md`. Gere **um export Builder por sub-bot**, mais manifesto de serviços do roteador e mapa de correspondência Figma → blocos. Manifesto de arquitetura não é payload administrativo validado da Blip.
- Preserve IDs em revisões; mantenha IDs Figma separados dos IDs Blip. Reutilize somente estruturas observadas pertinentes, com novos IDs de ação/conexão quando necessário. Faça posições legíveis dentro de cada Builder, sem copiar escala/coordenadas gigantes do Figma.
- Preserve a ordem das etapas e junções do Figma. No Builder, organize a jornada em árvore de cima para baixo, com bifurcações à esquerda e à direita junto à decisão. Coloque implementações auxiliares próximas da etapa correspondente. O root `onboarding` mantém o título **Início**.
- Para espaçamento, aplique o padrão Builder aprovado em 2026-11-11 em `knowledge/guides/builder-structured-navigation.md`: use a altura de cada cartão, incluindo linhas do título e tags, para posicionar os sucessores com margens curtas e folga para as conexões. Preserve as cores originais e confira uma prévia das posições finais.
- Use `blip-whatsapp` para formulários WhatsApp Flows, `blip-desk` para o serviço humano e `blip-scripts` para Scripts 2.0, apenas conforme a jornada exigir. Um desenho de formulário não contém o flow ID publicado, webhook/data exchange nem schema completo da integração.
- Valide cada export com `python scripts/check_flow.py <arquivo>`. Depois valide referências entre serviços, prioridades das condições, variáveis, falhas de integração, cancelamento de timers, atendimento fora de horário e eventos sem duplicação. O validador atual é parcial e não testa redirects entre bots.

## Entrega e economia de contexto

Comece com resumo de acesso, arquitetura, cobertura visual e lacunas. Entregue especificação/JSON conforme o pedido, sem declarar implantação quando só houve geração. Guarde screenshots e extrações privadas em `.local/figma/<projeto-data>/`, com manifesto, hashes, IDs e cobertura. Reutilize o cache da mesma revisão; faça nova leitura se houver mudanças relevantes. Não carregar o arquivo inteiro nem a base Blip completa em cada tarefa.

## Padrão de tracking fornecido em 2026-10-05

Para tracking, transcrever rótulo lateral e remover sufixo do evento para obter título do bloco (`Bloco inicio flows consulta marca exibicao` → `Bloco inicio flows consulta marca`). Preservar IDs e Início. Modelos fornecidos: Exibição na entrada, Input na saída, sem categorias inventadas ou correções silenciosas. Blocos técnicos sem rótulo mantêm nome e não recebem jornada; mensagens sem fonte são removidas; mensagem comercial comprovada sem rótulo analítico mantém essa pendência, sem categoria inventada. Ler `knowledge/guides/tracking-standard.md`.

## Exceções e fidelidade à fonte (provided, 2026-10-05)

O bloco padrão **Exceções** nunca contém fraseologia, mensagem, indicador de digitação, input (mesmo `bypass:true`), espera/expiration ou sugestões. Seu `$contentActions` é `[]`. Somente ações de entrada/saída e condições/saída são permitidas; não adicionar tracking de mensagem onde não há mensagem.

Para jornadas vindas de Figma/print, não completar lacunas com recuperação geral, menus de continuidade, coleta manual, despedidas, réguas ou gravações extras não desenhadas. Diferenciar código técnico necessário de novos comportamentos ao usuário. Vincular cada mensagem, opção e integração à fonte; se um destino estiver ausente, registrar gap e solicitar a especificação, sem inventar pergunta, repetir mensagem, transferir ou encerrar automaticamente. Uma referência “Perguntas pelo bot” não fornece seu questionário. Se forem entregues destinos nulos, sinalizar a pendência no editor/relatório e declarar o artefato rascunho não publicável.

## Prefixos de integração no título (provided, 2026-10-05)

Identificar o bloco pelo prefixo em maiúsculas, entre colchetes, à esquerda do nome: **`[API] Nome do bloco`** para chamada de API, **`[SHEETS] Nome do bloco`** para integração Google Sheets e **`[GPT] Nome do bloco`** para integração GPT. Para outras integrações, usar o identificador correspondente no mesmo formato. Isso é parte de `$title`, não uma tag colorida em `$tags` e não uma mudança de ID.

Classificar pelo que o bloco executa, não apenas por seu nome: preparo de parâmetros ou decisão sem chamada não recebe `[API]`; salvar dados com integração Sheets recebe `[SHEETS]`. Preserve o texto base do título, Início, IDs, layout, paleta e ações. O bloco Início conserva o nome original; chamadas de integração devem ficar em blocos subsequentes quando necessário. Os rótulos são convenção fornecida pelo usuário, não exigência universal da Blip.

Confirmação do usuário em 2026-10-05: prefixar **somente integrações de negócio**. Chamadas de API usadas exclusivamente por tracking não tornam o bloco `[API]`. Sheets usa `[SHEETS]` e IA usa `[GPT]`, sem prefixo `[API]` adicional pelo transporte HTTP. Não criar integrações só para aplicar rótulos. Em bloco de mensagem que também executa integração de negócio, manter o prefixo do negócio e o nome base da fonte; os modelos exatos de tracking continuam intactos.
