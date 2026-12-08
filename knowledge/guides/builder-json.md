# JSON de Builder: estrutura observada

## Três formatos diferentes

1. **Export do editor**: `{flow, globalActions}` no botão Baixar fluxo observado. Outro export publicado e a composição via API também incluem `configuration`.
2. **Bucket de fluxo**: somente o objeto `flow`, indexado pelos IDs dos blocos. Enviar o export inteiro ao bucket acrescentaria um nível incorreto.
3. **Runtime compilado**: estados com `inputActions`, `input`, `outputActions`, `outputs` e eventualmente `afterStateChangedActions`. A publicação do Portal compila o editor e atualiza a configuração de `builder.hosting`. Consulte `publication.md`.

`published_flow` é o documento publicado do editor, não uma garantia de que escrever nele atualize o runtime. Configurações e ações globais ficam em documentos separados; não substituir as existentes por defaults de um exemplo.

## Anatomia de bloco

### Requisito de importação do Portal

**Provided, 2026-10-07:** usar UUID nos IDs de blocos comuns, preservando identificadores nativos (`onboarding`, `fallback`, `welcome` da origem) e IDs específicos de extensão. Não criar IDs semânticos de etapas; manter nomes legíveis em `$title`. Este é padrão solicitado do projeto, distinto das verificações reais de importação abaixo. Para Go To, decisões nativas e cascata de exceções, ver [organização e navegação](builder-structured-navigation.md).

Mesmo uma jornada de dois blocos precisa preservar `fallback` como bloco técnico **Exceções**, com `$contentActions: []`. Não inventar mensagens ou destinos para preencher esse bloco. `scripts/check_flow.py` verifica a presença dos dois blocos obrigatórios, além das suas verificações estruturais parciais.

| Campo | Função |
|---|---|
| `id` | Deve coincidir com a chave em `flow` |
| `root: true` | Entrada principal; exatamente uma por fluxo do exemplo |
| `$title` | Nome no editor; não é o destino da conexão |
| `$position: {left,top}` | Coordenadas em strings com `px` |
| `$contentActions` | Sequência ordenada de wrappers `action` e `input` |
| `$enteringCustomActions` | Executadas ao entrar, antes do primeiro conteúdo |
| `$leavingCustomActions` | Executadas depois do conteúdo/entrada, antes de escolher saída |
| `$conditionOutputs` | Saídas condicionais ordenadas |
| `$defaultOutput.stateId` | Fallback quando nenhuma condição corresponde |
| `$inputSuggestions` | Sugestões da entrada no editor; não substituem condições |
| `$tags` | Etiquetas visuais; preservar objetos, cores e rótulos existentes |
| `$invalid*` | Diagnósticos do editor; `false` sozinho não comprova validade |
| `$localCustomActions`, `$afterStateChangedActions` | Ganchos adicionais; preservar quando presentes |

**Provided, 2026-10-06:** as tags técnicas coloridas do **Blip Addons** devem seguir exatamente o padrão do export mais recente, conforme `guides/builder-auto-tags.md`: rótulo do tipo real, cor correspondente, `canChangeBackground:false` e ID `blip-tag-<uuid>`. Preservar essas tags ao resetar a aparência; elas não são etiquetas decorativas introduzidas pelo gerador. Os prefixos de integração em `$title` permanecem uma convenção separada. A análise local do Addons 1.3.9 documenta paleta e associação; não comprova execução automática no Portal.

### Conteúdo e entrada

```json
{
  "action": {
    "$id": "uuid-da-acao",
    "$typeOfContent": "text",
    "type": "SendMessage",
    "settings": {"id": "uuid-da-mensagem", "type": "text/plain", "content": "Olá, {{contact.name}}!"},
    "$cardContent": {"document": {"id": "uuid-da-mensagem", "type": "text/plain", "content": "Olá, {{contact.name}}!"}, "editable": true, "deletable": true, "position": "left"}
  },
  "$invalid": false
}
```

Entrada tem `{input:{bypass:false,...}}`; `false` espera resposta, `true` segue sem esperar. Pode armazenar `variable`, validar tipo/regex e configurar expiração conforme suporte do editor/runtime. A posição da entrada na sequência importa: conteúdos anteriores e posteriores podem ser compilados em fases diferentes. O catálogo experimental inseriu uma entrada entre mensagens; não achatá-la para o fim sem revisar a jornada.

O Portal frequentemente insere `chat-state` antes de conteúdos; seu intervalo observado é em milissegundos. Contador visual de conteúdos não equivale ao tamanho bruto de `$contentActions`.

### Condições e destinos

```json
{"stateId":"proximo-bloco","typeOfStateId":"state","$id":"uuid-condicao","$connId":"uuid-conexao","conditions":[{"source":"input","comparison":"equals","values":["Sim","1"]}],"$invalid":false}
```

- `stateId` aponta para ID, nunca `$title`. `$connId` identifica a conexão visual; `$contentId` pode ligar uma condição à opção do menu que a originou.
- `typeOfStateId: "variable"` permite destino `{{nextState}}`. O Portal avisa que a seta desse destino dinâmico não será exibida; validar em runtime.
- `conditions` no SDK público são combinadas por **AND**; dentro de uma condição, `values` usa **OR** por padrão, ou `operator:"and"`. `notEquals` com OR tem tratamento próprio: exige não corresponder a nenhum valor. Não converter isso mecanicamente para OR de desigualdades.
- Fontes do SDK: `input`, `context` + `variable`, `intent`, `entity` + `entity`.
- Comparações do SDK: `equals`, `notEquals`, `contains`, `startsWith`, `endsWith`, `greaterThan`, `lessThan`, `greaterThanOrEquals`, `lessThanOrEquals`, `matches`, `approximateTo`, `exists`, `notExists`. As duas últimas não recebem `values`.
- O SDK representa prioridade de saída com `order`; o export usa uma lista ordenada. Não rearranjar saídas sem entender sobreposição das condições.
- Um menu criado pela UI gera condições sem destino: ficam inválidas até serem conectadas. Não ignorar esse passo.

Fonte da semântica: [Models do SDK Blip, commit consultado](https://github.com/takenet/blip-sdk-csharp/tree/494b32d30c9e68e4d86a01e92123de6b22bed85f/src/Take.Blip.Builder/Models). Código público não comprova a versão implantada de todo tenant.

## Organização visual

**Padrão vigente, provided em 2026-11-11:** organizar o Builder em árvore de cima para baixo, com bifurcações à esquerda e à direita, e calcular as posições pela altura de cada cartão. Quando houver referência visual, preserve a ordem das etapas e das junções. Mantenha `onboarding` com o título **Início**. Para posicionamento e revisão visual, siga [Organização, IDs e navegação nativa do Builder](builder-structured-navigation.md#organização-e-decisões).

Preferir etapas de cima para baixo, ramos lado a lado e uma coluna para exceções. No gerador: início `(480,80)`, menu `(480,250)`, ramos `(160/480/800,460)`. Usar espaço para títulos e linhas, preservar IDs ao reposicionar. IDs especiais (`onboarding`, `fallback`, `end`) não são bons nomes para blocos comuns; o editor renderizou `end` com aparência especial, então o exemplo usa `finish`.

**Provided, 2026-10-05 (refinamento):** usar distâncias curtas sem encostar os blocos e manter as cores originais do Builder. Não recolorir por etapa nem adicionar etiquetas decorativas coloridas sem solicitação. Para restaurar o padrão de um candidato que recebeu cores do gerador, remover somente os overrides introduzidos (`addonsSettings.backgroundColor` e tags decorativas); preservar extensões/metadados reais da origem. Dimensionar margens pelo tamanho dos blocos no canvas; a prévia local é uma aproximação e não comprova dimensões do Portal.

As saídas padrão podem não aparecer como setas permanentes no canvas. O exemplo inclui condições explícitas `matches: [".*"]` para as ligações iniciais visíveis, como o export padrão observado. Conferir destinos no painel, além da aparência do canvas.

## Blocos especiais

- **Humano**: ID observado `desk:<uuid>`, `deskStateVersion`, `ForwardToDesk` na entrada, `LeavingFromDesk` após trocar estado; saídas de disponibilidade/atendimento. A UI do lab informa dependência de integração Desk. Não é só uma mensagem de transbordo.

- **Pagamento**: ID `payment:<uuid>`, `stateVersion`, `$toolActionsMapping`, ações e variáveis geradas. UI oferece link, PIX e boleto com integração. A amostra não realizou transação e não está configurada para uso. Não reconstruir seu template a partir de uma descrição curta.
- **Catálogo**: no lab abriu convite para instalar Smart Sales; nenhum bloco funcional foi criado. Não presumir schema disponível sem essa dependência.
- **Biblioteca/Nova integração/AI Answers**: opções ou dependências observadas; não afirmar teste integral dessas extensões.

## Inspeção e revisão de arquivos

Organize cada bot como conjunto de `flow`, `configuration` e `globalActions`, mesmo que estejam em arquivos separados. Leitura incompleta de um componente não autoriza sobrescrevê-lo por vazio. Para revisões, mantenha IDs e campos desconhecidos; ações/saídas são listas cuja ordem pode mudar o comportamento.

Compare separadamente mensagens, condições, scripts, configurações e organização visual. Verifique variáveis consumidas antes de definidas, entrada em outro serviço, ações globais, blocos inalcançáveis, falhas de integração e caminhos críticos. Essas verificações semânticas ainda exigem revisão do agente; o validador local não implementa um lint completo nem alcançabilidade entre todos os bots.

Minificar e expandir não são operações neutras por definição: o SDK de terceiros inspecionado remove/recompõe metadados de digitação e pode perder duração personalizada. Preserve o export integral como fonte; formas reduzidas servem apenas para consulta se sua transformação não foi comprovada reversível. Veja `knowledge/guides/sdk.md` para a evidência.

### Revisão semântica de modelos fornecidos

- Ações de entrada, conteúdo/entrada do usuário, ações de saída e destinos têm fases distintas. Preservar a ordem real; uma ação condicional só executa quando suas condições correspondem. A ausência de espera em uma etapa técnica não é inatividade.
- Ações globais acompanham o ciclo de entrada/espera, não devem ser copiadas para cada bloco supondo equivalência. Antes de mover uma ação local para global, verificar quando ela dispara e efeitos sobre as demais etapas. Não mover os modelos de tracking protegidos.
- Avaliar saídas da mais específica à mais geral conforme a ordem efetiva. Saída padrão e condicional com o mesmo destino podem preservar uma conexão visível; não apagar como redundância sem conferir condição, ordem e representação no editor.
- Título não é identificador. Títulos repetidos, inclusive `[GO TO]`, não provam colisão de IDs. Não impor limite de título ou rejeição por duplicidade apenas porque consta no agente fornecido; confirmar o validador do alvo se isso for relevante.
- `id`, `$id`, `$connId`, `root`, prévias e metadados de extensão têm funções de integridade/editor. Preservá-los na edição e gerar os identificadores necessários em elementos novos. Campos desconhecidos não são lixo; flags `$invalid*` não substituem validação.
- Comparações simples ficam em condições nativas. Uma flag booleana é adequada quando já representa o resultado necessário; não criar script intermediário só para converter toda decisão em booleano.
- Distinguir variáveis de contexto (`{{nome}}`), contato (`{{contact.name}}`), configuração (`{{config.nome}}`), recurso (`{{resource.nome}}`) e sistema (`input`, `state`, `calendar`, `application`, `tunnel`). Campos `agent.*` de respostas prontas Desk e `aiAgent.*` não são propriedades gerais do contato. Confirmar disponibilidade no contexto real; o catálogo fornecido não é exaustivo.
- Preservar o formato real de `configuration` quando presente e os documentos separados quando aplicável. Na arquitetura com roteador, manter as configurações de negócio nos recursos já definidos; não duplicar IDs em cada filho por causa de um exemplo.

Para formulário WhatsApp, usar [contrato de integração](whatsapp-flows-builder.md). Padrões de nomes, timeout e validação do exemplo não substituem a jornada alvo.

## Ferramentas locais

- `scripts/flow_tools.py inspect <export.json>`: resumo de blocos, tipos, entradas, posições e destinos; `diff <antes> <depois>` compara estados e demais documentos, sem imprimir conteúdo/código/valores. Aceita export ou mapa de estados reconhecível e rejeita runtime compilado. Não altera os arquivos.
- `scripts/check_flow.py`: valida IDs, root, referências, saídas sem destino, scripts incompletos e ciclos automáticos incondicionais; avisa divergência entre mensagem e representação visual. É parcial, não um compilador.
- `scripts/analyze_builder_exports.py`: inventário de campos e contagens, sem valores privados. Resultado em `knowledge/observations/builder-schema-inventory.json`.

Para publicar e testar, usar `blip-publish`; consultar observação da sessão para saber o que realmente passou.

## Blocos exclusivos de Redirect (provided, 2026-10-06)

O usuário determinou separar condições de decisão de blocos de transferência para outro fluxo. Validar destino/recursos, persistir dados e executar tracking em bloco anterior; sucesso aponta para bloco somente com a ação `Redirect`, sem scripts, conteúdo/input ou `$conditionOutputs`. Endereço/contexto existentes permanecem. A saída padrão nativa do Builder para retorno do serviço pode ser mantida, sem convertê-la em decisão de jornada. V12 de Captação aplicou esse padrão a ATH e Finalização; verificações offline não comprovam transferência real.

## Exceções e fidelidade à fonte (provided, 2026-10-05)

O bloco padrão **Exceções** nunca contém fraseologia, mensagem, indicador de digitação, input (mesmo `bypass:true`), espera/expiration ou sugestões. Seu `$contentActions` é `[]`. Somente ações de entrada/saída e condições/saída são permitidas; não adicionar tracking de mensagem onde não há mensagem.

Para jornadas vindas de Figma/print, não completar lacunas com recuperação geral, menus de continuidade, coleta manual, despedidas, réguas ou gravações extras não desenhadas. Diferenciar código técnico necessário de novos comportamentos ao usuário. Vincular cada mensagem, opção e integração à fonte; se um destino estiver ausente, registrar gap e solicitar a especificação, sem inventar pergunta, repetir mensagem, transferir ou encerrar automaticamente. Uma referência “Perguntas pelo bot” não fornece seu questionário. Se forem entregues destinos nulos, sinalizar a pendência no editor/relatório e declarar o artefato rascunho não publicável.

## Prefixos de integração no título (provided, 2026-10-05)

Identificar o bloco pelo prefixo em maiúsculas, entre colchetes, à esquerda do nome: **`[API] Nome do bloco`** para chamada de API, **`[SHEETS] Nome do bloco`** para integração Google Sheets e **`[GPT] Nome do bloco`** para integração GPT. Para outras integrações, usar o identificador correspondente no mesmo formato. Isso é parte de `$title`, não uma tag colorida em `$tags` e não uma mudança de ID.

Classificar pelo que o bloco executa, não apenas por seu nome: preparo de parâmetros ou decisão sem chamada não recebe `[API]`; salvar dados com integração Sheets recebe `[SHEETS]`. Preserve o texto base do título, Início, IDs, layout, paleta e ações. O bloco Início conserva o nome original; chamadas de integração devem ficar em blocos subsequentes quando necessário. Os rótulos são convenção fornecida pelo usuário, não exigência universal da Blip.

Confirmação do usuário em 2026-10-05: prefixar **somente integrações de negócio**. Chamadas de API usadas exclusivamente por tracking não tornam o bloco `[API]`. Sheets usa `[SHEETS]` e IA usa `[GPT]`, sem prefixo `[API]` adicional pelo transporte HTTP. Não criar integrações só para aplicar rótulos. Em bloco de mensagem que também executa integração de negócio, manter o prefixo do negócio e o nome base da fonte; os modelos exatos de tracking continuam intactos.
