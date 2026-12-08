# Figma para Blip: análise visual, grafo e geração por serviço

Procedimento da skill `blip-figma`. A arquitetura de roteador com um sub-bot por quadrante funcional é **provided** pelo usuário deste projeto, não uma exigência universal da Blip. Solicitação de análise mantém Figma e Blip sem mudanças externas.

## 1. Extração com poucas chamadas

Identifique arquivo/página; obtenha estrutura somente até os quadrantes e guarde IDs. Capture uma imagem por quadrante e pelas regras auxiliares relevantes. Use render com contexto (padrão `contentsOnly:false`) para preservar setas sobrepostas; render isolado pode ocultar conexões parentadas à página. Uma imagem geral mostra composição; detalhes pequenos exigem imagens de grupos/nós específicos, não suposição por OCR.

Use `use_figma` com código exclusivamente de consulta após carregar a skill correspondente. Troque a página no máximo uma vez por chamada via `setCurrentPageAsync`. Leia `characters` apenas de nós de texto. As instâncias podem ter textos reais diferentes do nome da camada; não alterar/destacar/desagrupar instâncias para lê-las. Não usar seleção do usuário como escopo implícito quando o link identifica a página inteira.

Armazene payloads e imagens originais em `.local/`; o índice deve conter só cobertura e referências de evidência. URLs temporárias de assets são privadas e expiram: não incluí-las em skills ou índices. Não baixar de novo o que está íntegro no cache da mesma revisão. O limite de chamadas do plugin não autoriza elevar plano ou mudar permissões; registre o bloqueio e continue com evidência já suficiente. Revalidar só o que continuar necessário.

## 2. Leitura visual e lógica

Faça duas passagens: visão geral de quadrantes e direção da jornada, depois leitura dos ramos críticos com texto/geometria lado a lado.

| Elemento no Figma | Interpretação inicial | Verificação necessária |
|---|---|---|
| Quadrante funcional com cabeçalho | Um sub-bot no roteador | Nome, entrada e limites confirmados pelo usuário/desenho |
| Balão de mensagem | Conteúdo enviado pelo bot | Texto, ordem, variável e canal |
| Quick reply/menu | Mensagem + espera + condições | Todas as opções, destino e inesperado |
| Tela de celular com formulário | Candidato a WhatsApp Flow | Campos, tipos, payload de retorno e erro; não gerar um bloco por ícone decorativo |
| Decisão | Condições de saída ou processamento | Fonte da variável, domínio de valores, prioridade, fallback |
| “Ir para” dentro do serviço | Referência a outra etapa | Resolver o bloco mencionado; não é sub-bot por padrão |
| “Transbordo/Redireciona para” outro quadrante | Transferência de serviço | Serviço/identidade e contexto, não `stateId` remoto |
| Atendimento humano | Ciclo de Desk no sub-bot responsável | Integração, fila, indisponibilidade, encerramento, retorno |
| Tracking ao lado da mensagem | Ação analítica | Categoria, ação, extras e momento; não enviar rótulo como mensagem |
| “Salvar na planilha”/API | Integração | Contrato de entrada/saída, falha, duplicação/idempotência |
| Régua de inatividade | Eventos agendados da etapa proprietária | Marcos de tempo, retomada e cancelamento |
| Backup, roadmap, nota e variante oculta | Referência/exclusão ou pendência | Nunca converter automaticamente em jornada ativa |

Verifique visibilidade de todos os ancestrais, opacidade, bounds absolutos, recorte dos contêineres e o render. Um nó `visible:true` fora do quadrante não prova que o cliente deva receber o texto. Inversamente, conteúdo parentado fora de uma seção pode aparecer dentro dela. Não use só hierarquia nem só coordenadas para atribuir proprietário.

Cada aresta registra origem, evento/opção/condição, destino, direção e evidência. Linhas próximas/cruzadas não provam ligação. Leia ponta da seta e rótulo do ramo; se não for possível identificar uma ponta, não complete pelo “caminho mais provável”. Guarde explicitamente `unresolved`. A estrutura de um componente de seta pode ser apenas um vetor sem referência semântica aos blocos.

Estados repetidos visualmente podem ser referências à mesma etapa ou cópias diferentes. Resolva pela identidade, texto, entrada e conexões, não apenas pelo título. Mantenha correspondência muitos-para-muitos: uma decisão desenhada pode exigir mais de um bloco Blip; várias mensagens consecutivas podem caber no mesmo bloco.

## 3. Especificação intermediária

Antes dos JSONs, monte uma especificação local. O formato abaixo é um **contrato de projeto**, não schema de API Blip/Figma. Campos não conhecidos ficam `null` e geram pendência, não um destino fictício publicável.

```json
{
  "source": {"fileKey": "arquivo", "pageId": "pagina", "observedAtUtc": "data", "revision": null},
  "architecture": {
    "kind": "router-with-sub-bots",
    "router": {"botId": null, "tenant": null, "defaultService": null},
    "services": [{"key": "captacao", "label": "Captação", "figmaQuadrantId": "node", "serviceName": null, "botId": null, "identity": null, "entryBlockId": null}]
  },
  "nodes": [{"key": "captacao.consulta", "service": "captacao", "kind": "integration", "sourceNodeIds": ["node"], "text": null, "inputs": [], "outputs": [], "evidence": "observed-ui", "resolution": "pending"}],
  "edges": [{"from": "captacao.consulta", "to": null, "kind": "internal", "trigger": "success", "condition": null, "sourceNodeIds": ["seta"], "evidence": "observed-ui", "resolution": "pending"}],
  "variables": [],
  "integrations": [],
  "forms": [],
  "timers": [],
  "events": [],
  "excluded": [],
  "openQuestions": [],
  "testCases": []
}
```

Campos por entidade:

- **Serviço:** quadrante, propósito, nome lógico, vínculo real no roteador, ID técnico, identidade e entrada. Sugestão de nome não equivale a vínculo provisionado.
- **Variável:** nome normalizado, aliases do Figma, tipo, produtor, consumidores, obrigatoriedade, default documentado e escopo. Decidir contexto local, contato/extras, configuração ou passagem entre serviços; não assumir compartilhamento automático.
- **Integração:** finalidade, endpoint/método quando fornecidos, referência de segredo, request, schema de response, status, timeout e caminhos de falha. “Alta/média/baixa” no desenho não prova enum/limiares da API real.
- **Formulário:** etapas, campos, validações, pré-preenchimento, edição, envio, cancelamento, erros e retomada. WhatsApp Flow é artefato separado, com ID/versão/dependências próprios; a publicação do Builder não o publica.
- **Timer:** proprietário, gatilho, atraso e referência temporal, elegibilidade, identificador de versão da jornada, cancelamento/retomada e destino. Confirmar persistência e mecanismo de agendamento. Resposta, novo formulário, transbordo e encerramento devem invalidar timers que perderam sentido.
- **Evento:** categoria, ação, extras permitidos, momento e condição; evitar duplicações e dados pessoais desnecessários.
- **Pendência:** evidência, impacto, pergunta objetiva e parte bloqueada. Contradições comerciais/legais permanecem pendentes até decisão; não alterar silenciosamente texto original.

Um caminho de encerramento desenhado dentro de Atendimento Humano não prova uma transferência para o sub-bot Finalização. Apesar de existir esse serviço separado, preserve a ambiguidade e confirme o destino; não causar mensagem de despedida duplicada por uma convenção inventada.

## 4. Geração Blip

Leia os guias JSON/actions e use exemplos observados por tipo. Entregue, conforme o pedido:

1. `specification.json` e pendências;
2. `router-manifest.json` com serviços, IDs/bindings reais ou não resolvidos;
3. `bots/<servico>/builder-export.json` para cada sub-bot;
4. `source-map.json` ligando nodes Figma, blocos/actions Blip e decisões;
5. dependências de WhatsApp Flows, scripts, integrações e casos de teste.

O roteador normalmente exige configuração administrativa própria, não o mesmo JSON Builder dos filhos. Não inventar um export de roteador nem enviar o manifesto direto a um endpoint. Distinguir `serviceName`, bot ID, tenant e credencial; validar cada vínculo antes de resolver uma ação Redirect. Campos de exemplo não tornam um artefato pronto para publicar.

Cada export de sub-bot tem root local e destinos internos existentes. Transferências entre serviços usam a estrutura real de Redirect/contexto do ambiente; o ID de bloco de um bot não é destino local válido de outro. Subfluxos do Builder só entram para reutilização interna quando a jornada exigir, sem substituir a separação solicitada pelo usuário.

Para layout, organize cada fluxo em árvore de cima para baixo, com bifurcações à esquerda e à direita. Preserve a ordem das etapas e junções do Figma. Calcule o espaçamento pela altura dos cartões do Builder, seguindo [Organização, IDs e navegação nativa do Builder](builder-structured-navigation.md#organização-e-decisões). Não copiar cabeçalhos, telefones ilustrativos, notas e tracking como mensagens. Mantenha os textos aprovados e registre correções propostas de placeholders separadamente.

**Provided, 2026-10-05:** localizar cada etapa e suas recuperações na mesma região. Revisar uma prévia das posições reais para detectar cruzamentos e blocos isolados. `onboarding` conserva o nome **Início**. Configurações relacionadas ficam em recursos JSON do roteador; scripts recebem `resource.nome` inteiro, fazem parse interno e incluem apenas helpers necessários. Requisições ficam em `ProcessHttp` sempre que possível.

A geração é independente do acesso de escrita ao Portal. Prossiga com JSON e especificação mesmo que provisionamento/publicação estejam indisponíveis, mas não chame de executável completo se integrações ou destinos permanecem bloqueados. Antes de implementar regras atuais de canal, validar fontes oficiais; uma anotação de janela “72h” no design não é prova de regra universal.

## 5. Critérios de revisão

- Cobertura de cada quadrante: mensagens, opções, decisões, setas, falhas, saída e retorno, com percentuais/contagens somente se medidos.
- Nenhuma transição entre sub-bots simulada como `stateId` local; manifesto e source-map consistentes.
- Caminhos condicionais completos, prioridade explícita, fallback e prevenção de ciclos automáticos sem espera.
- Testes incluem entrada orgânica/campanha, formulário OK/erro/abandono, API OK/erro e todos os resultados, dentro/fora de horário, atendimento indisponível, encerramento por agente/usuário/inatividade, retomada e cancelamento de timers.
- `check_flow.py` passa em cada export, seguido de revisão manual de Redirect, timers, contratos e contexto. Somente uma conversa real valida o comportamento implantado.
- Figma continua intacto; JSON não foi aplicado/publicado por consequência implícita da análise. Se autorizado a implantar, seguir `blip-publish` e as restrições do ambiente.

## Evidência deste procedimento

## Exceções e fidelidade à fonte (provided, 2026-10-05)

O bloco padrão **Exceções** nunca contém fraseologia, mensagem, indicador de digitação, input (mesmo `bypass:true`), espera/expiration ou sugestões. Seu `$contentActions` é `[]`. Somente ações de entrada/saída e condições/saída são permitidas; não adicionar tracking de mensagem onde não há mensagem.

Para jornadas vindas de Figma/print, não completar lacunas com recuperação geral, menus de continuidade, coleta manual, despedidas, réguas ou gravações extras não desenhadas. Diferenciar código técnico necessário de novos comportamentos ao usuário. Vincular cada mensagem, opção e integração à fonte; se um destino estiver ausente, registrar gap e solicitar a especificação, sem inventar pergunta, repetir mensagem, transferir ou encerrar automaticamente. Uma referência “Perguntas pelo bot” não fornece seu questionário. Se forem entregues destinos nulos, sinalizar a pendência no editor/relatório e declarar o artefato rascunho não publicável.

## Prefixos de integração no título (provided, 2026-10-05)

Identificar o bloco pelo prefixo em maiúsculas, entre colchetes, à esquerda do nome: **`[API] Nome do bloco`** para chamada de API, **`[SHEETS] Nome do bloco`** para integração Google Sheets e **`[GPT] Nome do bloco`** para integração GPT. Para outras integrações, usar o identificador correspondente no mesmo formato. Isso é parte de `$title`, não uma tag colorida em `$tags` e não uma mudança de ID.

Classificar pelo que o bloco executa, não apenas por seu nome: preparo de parâmetros ou decisão sem chamada não recebe `[API]`; salvar dados com integração Sheets recebe `[SHEETS]`. Preserve o texto base do título, Início, IDs, layout, paleta e ações. O bloco Início conserva o nome original; chamadas de integração devem ficar em blocos subsequentes quando necessário. Os rótulos são convenção fornecida pelo usuário, não exigência universal da Blip.

Confirmação do usuário em 2026-10-05: prefixar **somente integrações de negócio**. Chamadas de API usadas exclusivamente por tracking não tornam o bloco `[API]`. Sheets usa `[SHEETS]` e IA usa `[GPT]`, sem prefixo `[API]` adicional pelo transporte HTTP. Não criar integrações só para aplicar rótulos. Em bloco de mensagem que também executa integração de negócio, manter o prefixo do negócio e o nome base da fonte; os modelos exatos de tracking continuam intactos.
