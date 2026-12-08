---
name: blip-builder
description: Inspecionar, criar e alterar JSON de fluxos Blip Builder, com blocos, conexões, variáveis, integrações, layout e validação de jornada.
---

# Fluxos Builder

Para fonte Figma, comece com `blip-figma`: quadrantes funcionais viram sub-bots de um roteador. Para projeto conversacional completo, assuma `agents/architect.md` no mesmo agente.

Leia `knowledge/guides/builder-json.md` para estrutura e layout. Para cada ação/conteúdo, abra somente a referência em `knowledge/guides/builder-actions.md` e sua amostra em `examples/builder-catalog/`. Scripts 2.0 usam `blip-scripts`, transferências usam `blip-router` e atendimento usa `blip-desk`.

## Padrões de desenvolvimento fornecidos pelo usuário

- **Padrão de layout fornecido em 2026-11-11:** em todo layout criado ou reorganizado no Builder, alinhe a jornada principal em árvore de cima para baixo, com bifurcações à esquerda e à direita junto à decisão. Reúna os caminhos abaixo dos ramos que convergem. Mantenha erros, retomadas e coleta alternativa próximos da etapa que os aciona. Preserve a ordem das etapas e junções de referências Figma ou visuais.
- **Espaçamento dinâmico:** calcule cada posição a partir da altura dos cartões, incluindo quebra do título, fileiras de tags e outros elementos visíveis. Use margens curtas com folga para as conexões e evite grade com espaçamento fixo. Preserve as cores originais e confira uma prévia baseada nos valores de `$position`. Em ajustes só de layout, compare o export para confirmar alterações exclusivamente em `$position`. Ver `knowledge/guides/builder-structured-navigation.md`.
- Preservar e adotar as **tags técnicas coloridas do Blip Addons** em `$tags`, conforme o export mais recente e `knowledge/guides/builder-auto-tags.md`: rótulo exato do tipo (`SetVariable`, `MergeContact`, `SendMessage`, `ExecuteScript`, `ExecuteScriptV2`, etc.), cor fixa correspondente, `canChangeBackground:false` e ID `blip-tag-<uuid>`. Associar às ações/conteúdos reais e evitar duplicatas, respeitando a ordem e as regras do plugin documentadas. Manter IDs existentes; gerar novos só para tags novas. Reset de cor/formato não remove essas tags técnicas. Não confundir com os prefixos de integração em `$title` nem criar rótulos traduzidos/paletas próprias. Padrão fornecido em 2026-10-06 e conferido no export `prdcaptacao13 (3).json` e no código local do Addons 1.3.9.
- Preservar o ID especial `onboarding` e seu nome original **Início**. Não acrescentar numeração ou renomeá-lo para a primeira regra de negócio; essa regra pode ter um bloco subsequente.
- Padrão de organização fornecido em 2026-10-07: ler `knowledge/guides/builder-structured-navigation.md`. Blocos comuns usam UUID, sem IDs semânticos personalizados; preservar IDs nativos e identificadores reais de extensão (WW quando houver). Usar Go To locais para saltos longos, Redirect dedicado e condições/ações nativas para decisões simples. Centralizar parsers duplicados quando o contrato do input/retorno for preservado. Não copiar serviços/subflows/mensagens dos exports de referência.
- Antes de cada mensagem do bot, por padrão inserir **Digitando/typing de 1000 ms** (`application/vnd.lime.chatstate+json`, `state:composing`, `interval:1000`) imediatamente antes do envio, inclusive menus e mensagens dinâmicas de WhatsApp Flow. Reutilizar e ajustar o typing imediatamente anterior em vez de duplicar; acompanhar o documento de prévia e as condições de envio. Não adicionar conteúdo a Exceções ou blocos sem mensagem, nem alterar blocos explicitamente protegidos. Padrão fornecido em 2026-10-06; modelo em `examples/builder-catalog/chat-state.json`.
- Usar o componente nativo **Requisição HTTP (`ProcessHttp`)** sempre que comportar a integração. Scripts preparam parâmetros e tratam respostas; HTTP dentro de script exige necessidade concreta que o componente não cubra.
- Em **ProcessCommand**, o campo URI não pode ser inteiramente uma variável conforme erro relatado pelo usuário em 2026-10-05. Deixar o caminho literal e interpolar somente parâmetros/trechos (`/tickets?$filter={{ticketFilter}}`). Não aplicar ao componente de commands a mesma montagem de URI inteira usada em HTTP. Ver `blip-commands` e `knowledge/guides/builder-actions.md`.
- Ao solicitar **reset de cor/formato**, remover os overrides de apresentação `addonsSettings.backgroundColor`, `addonsSettings.textColor` e `addonsSettings.shape`, preservando outros metadados, lógica e posição. Usar os estilos nativos do Builder, sem trocar por outra paleta personalizada. Uma autorização posterior explícita para reset visual de todos os blocos pode incluir a apresentação dos Desk protegidos; sua lógica/esperas/saídas permanecem preservadas e a comparação deve isolar somente os campos de aparência autorizados.
- Toda requisição HTTP **POST** executada pela Blip deve ter body. Se não houver dados para enviar, usar **`{}`**; não omitir nem deixar o campo vazio. No JSON da ação `ProcessHttp`, definir `settings.body` como a string `"{}"`. Manter o corpo real quando a integração tiver payload (padrão fornecido pelo usuário em 2026-10-05).
- Scripts devem conter somente a lógica e as funções auxiliares efetivamente necessárias à ação. Não injetar uma biblioteca inteira em todos os scripts. Para entradas de recursos JSON, seguir `blip-scripts`: receber o recurso inteiro e fazer o parse no script.

Esses são padrões solicitados pelo usuário do Blip Agent em 2026-10-05; não constituem requisitos universais de toda a plataforma.

## Inspecionar e editar

Ao receber/exportar Builder com `shortNameOfSubflow`, aplicar `knowledge/guides/builder-subflow-integrity.md`. Antes de importação nativa, executar `python scripts/check_flow.py <pacote.json> --for-import` e não prosseguir com erros. Snapshot só do pai serve para análise/atualização específica do bucket, não para ser entregue como export completo. Implementação/configuração ausente precisa ser recuperada da fonte real.

1. Obtenha o estado atual pelo transporte escolhido com `blip-commands`. Diferencie export completo, mapa de estados do editor, rascunho e runtime compilado. Preserve `flow`, `configuration`, `globalActions` e campos desconhecidos; export sem uma seção não ordena apagá-la.
2. Use `python scripts/flow_tools.py inspect <arquivo>` para visão compacta e `--state <id>` para foco. O resumo omite mensagens, código e valores de configuração; IDs e títulos continuam visíveis. Leia trechos do JSON original só quando necessários e revise a saída antes de compartilhá-la.
3. Registre mensagens/rótulos, entrada capturada, condições, destinos e falhas antes de editar. Preserve IDs e o layout existente, salvo reorganização solicitada pelo usuário. Em estados novos, produza IDs de ações/conexões sem colisão e posições legíveis. Não remova metadados nem normalize indicadores de digitação só para economizar tokens.
4. Valide caminhos normais, entrada inesperada, API indisponível, encerramento, transbordo e retorno. Defina escopo de cada variável; HTTP deve armazenar status/corpo e tratar falhas. Análise de variáveis entre sub-bots depende do contexto compartilhado real.
5. Execute `python scripts/check_flow.py <export.json>` e `python scripts/flow_tools.py diff <antes.json> <depois.json>`. Verifique ainda opções sem saída, estados inalcançáveis, referências entre serviços, conteúdo dinâmico e semântica dos scripts; o check é parcial.
6. Para gravação autorizada, aplique documento correto, faça readback e confira canvas quando necessário. Ativação sempre usa `blip-publish`; não confundir rascunho salvo com publicado.

`scripts/generate_demo_flow.py` gera o exemplo conectado de sete blocos localmente. As amostras do catálogo contêm campos incompletos/URLs fictícias; não são um bot pronto para publicação. `examples/flows/` guarda exemplos e roundtrips observados.

Testes conversacionais exercitam uma versão efetivamente publicada e podem criar contatos, tickets ou chamadas externas. Defina o ambiente e os casos pelo pedido; validar JSON local não prova comportamento remoto.

## Padrão de tracking fornecido em 2026-10-05

Tracking segue `knowledge/guides/tracking-standard.md`: título igual à base do rótulo Figma sem sufixo do evento; Exibição na entrada e Input na saída. Usar `examples/tracking/` exatamente, mudando somente IDs únicos; informar melhorias antes de modificar código. Início permanece Início. Blocos técnicos sem rótulo mantêm nome técnico e não recebem jornada, conforme confirmação do usuário. Modelos são exceção explícita à preferência por HTTP nativo/reformatação.

## Exceções e fidelidade à fonte (provided, 2026-10-05)

O bloco padrão **Exceções** nunca contém fraseologia, mensagem, indicador de digitação, input (mesmo `bypass:true`), espera/expiration ou sugestões. Seu `$contentActions` é `[]`. Somente ações de entrada/saída e condições/saída são permitidas; não adicionar tracking de mensagem onde não há mensagem.

Para jornadas vindas de Figma/print, não completar lacunas com recuperação geral, menus de continuidade, coleta manual, despedidas, réguas ou gravações extras não desenhadas. Diferenciar código técnico necessário de novos comportamentos ao usuário. Vincular cada mensagem, opção e integração à fonte; se um destino estiver ausente, registrar gap e solicitar a especificação, sem inventar pergunta, repetir mensagem, transferir ou encerrar automaticamente. Uma referência “Perguntas pelo bot” não fornece seu questionário. Se forem entregues destinos nulos, sinalizar a pendência no editor/relatório e declarar o artefato rascunho não publicável.

## Prefixos de integração no título (provided, 2026-10-05)

Identificar o bloco pelo prefixo em maiúsculas, entre colchetes, à esquerda do nome: **`[API] Nome do bloco`** para chamada de API, **`[SHEETS] Nome do bloco`** para integração Google Sheets e **`[GPT] Nome do bloco`** para integração GPT. Para outras integrações, usar o identificador correspondente no mesmo formato. Isso é parte de `$title`, não uma tag colorida em `$tags` e não uma mudança de ID.

Classificar pelo que o bloco executa, não apenas por seu nome: preparo de parâmetros ou decisão sem chamada não recebe `[API]`; salvar dados com integração Sheets recebe `[SHEETS]`. Preserve o texto base do título, Início, IDs, layout, paleta e ações. O bloco Início conserva o nome original; chamadas de integração devem ficar em blocos subsequentes quando necessário. Os rótulos são convenção fornecida pelo usuário, não exigência universal da Blip.

Confirmação do usuário em 2026-10-05: prefixar **somente integrações de negócio**. Chamadas de API usadas exclusivamente por tracking não tornam o bloco `[API]`. Sheets usa `[SHEETS]` e IA usa `[GPT]`, sem prefixo `[API]` adicional pelo transporte HTTP. Não criar integrações só para aplicar rótulos. Em bloco de mensagem que também executa integração de negócio, manter o prefixo do negócio e o nome base da fonte; os modelos exatos de tracking continuam intactos.
