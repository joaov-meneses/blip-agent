# Catálogo de ações e conteúdos

## Ações

Wrapper comum: `{$id,type,settings,conditions,$title,$invalid}`. `$description`, `$inputSchema`, `continueOnError` e outros metadados podem ocorrer. Preservar os existentes.

| Ação | Campos em `settings` | Uso e cuidado |
|---|---|---|
| `SetVariable` | `variable`, `value`, `expiration` | Contexto; ausências/vazio têm semântica própria, não inventar defaults |
| `ExecuteScript`, `ExecuteScriptV2` | `function`, `source`, `inputVariables`, `outputVariable`; V1 observado também `LocalTimeZoneEnabled` | Ver `scripts-2.md`; entrada ordenada |
| `ProcessHttp` | `uri`, `method`, `headers`, `body`, `responseStatusVariable`, `responseBodyVariable` | Separar status/corpo; tratar não-2xx e falha de transporte. POST sem dados envia `body: "{}"`, conforme padrão do usuário |
| `ProcessCommand` | `to`, `from`, `method`, `uri`, `type`, `resource`, `variable` | Envelope LIME no runtime; autorização do bot não equivale à do Portal |
| `MergeContact` | `email`, `extras`, `subflowDefaultAction` na amostra | Mescla cadastro do contato; outros campos devem ser confirmados na documentação do contato |
| `TrackEvent` | `category`, `action`, `extras`, `subflowDefaultAction` | Instrumentação; não incluir segredos/PII sem necessidade |
| `Redirect` | `address`, `context` | Redireciona para serviço/endereço; diferente de conexão entre blocos do mesmo fluxo |
| `ForwardToDesk` | `{}` na amostra | Encaminhamento a atendimento com integração configurada |
| `LeavingFromDesk` | `{}` na amostra | Limpeza/retorno após sair do estado de Desk |
| `SendMessage` | `id`, `type`, `content`, `metadata` | Documento estruturado; acompanhar `$cardContent.document` |
| `SendRawMessage` | `type`, `rawContent`, `metadata` | Conteúdo dinâmico, interpolado; JSON de string precisa ser válido para seu MIME |
| `SendMessageFromHttp` | `uri`, `headers`, `type`, `$builderType`, `metadata` | Obtém conteúdo por HTTP; não confundir com ação ProcessHttp |

O menu padrão também mostrou Assistente de conteúdo, biblioteca de funções e lista de distribuição. SDK público define `ManageList` com `action` e `listName`; o schema da UI dessas três opções ainda precisa de ensaio específico. Não substituí-las por nomes inventados.

UI observada: 15 ações de entrada e 15 de saída no bloco padrão; o template de pagamento gerou mais ações internamente. Esses contadores **não são um limite universal do runtime**.

### Body de POST

**Provided, 2026-10-05:** o usuário determinou que POSTs executados pela Blip sempre enviem body. Sem dados da integração, preencher o campo Corpo com `{}`. No export, `settings.body` recebe a string JSON `"{}"`, e não string vazia, `null` ou campo ausente. Havendo payload, manter os dados exigidos pelo endpoint. Essa orientação aplica-se também a POSTs feitos por scripts quando houver necessidade de usar esse transporte; não alterar envelopes LIME.

Trecho de configuração de uma ação `ProcessHttp` sem dados para enviar:

```json
{
  "method": "POST",
  "uri": "https://example.invalid/integracao",
  "headers": {"Content-Type": "application/json"},
  "body": "{}",
  "responseStatusVariable": "httpStatus",
  "responseBodyVariable": "httpResponse"
}
```

É um padrão fornecido pelo usuário para o projeto; não houve ensaio remoto nesta atualização documental.

### URI de ProcessCommand (provided, 2026-10-05)

No componente **Executar command**, não preencher a URI inteira com uma variável, por exemplo `{{humanTicketQuery@uri}}`. O usuário forneceu screenshot do campo inválido e informou que a execução falha. Manter caminho literal e interpolar somente partes: `/tickets?$take={{humanTicketQuery@take}}&$filter={{humanTicketQuery@filter}}`. Scripts retornam parâmetros/filtros, com o encoding correspondente. A flexibilidade da URI de `ProcessHttp` não deve ser presumida em `ProcessCommand`. Esta limitação é relatada pelo usuário; não foi ensaiada remotamente nesta atualização.

## Conteúdos

Os exemplos em `examples/builder-catalog/` são wrappers derivados de **defaults do laboratório**, com URLs substituídas por `example.invalid`. Não são bots publicáveis isoladamente; gerar novos IDs quando duplicar. Não enviar as mídias fictícias antes de configurar URLs válidas.

| Editor | `$typeOfContent` / arquivo | MIME / estrutura |
|---|---|---|
| Texto | `text` (exemplo no fluxo gerado) | `text/plain`, string |
| Quick reply | `select-immediate.json` | `application/vnd.lime.select+json`, `text`, `scope:"immediate"`, `options[].text` |
| Menu | `select.json` | Mesmo MIME, sem `scope:immediate`; opções e saídas |
| Imagem | `media.json` | `application/vnd.lime.media-link+json`, `type:image/png`, `uri`, título, texto, aspectRatio |
| Carrossel | `document-select.json` | `application/vnd.lime.collection+json`, itemType document-select; items[].header e options[].label |
| Áudio | `media-audio.json` | media-link, `type:audio/mp3`, `uri` |
| Vídeo | `media-video.json` | media-link, MIME do vídeo, `uri` |
| Figurinha | `media-sticker.json` | media-link, `type:sticker/webp`, `uri` no default observado |
| Documento | `media-document.json` | media-link, `type:application/pdf`, `uri`, `title` |
| Digitando | `chat-state.json` | `application/vnd.lime.chatstate+json`, `state:composing`, `interval` |
| Enviar localização | `send-location.json` | location, `latitude`, `longitude`, `altitude`, `text` |
| Pedir localização | `ask-location.json` | input, `label`, `validation.rule:type` e MIME location |
| Web link | `web-link.json` | web-link, `uri`, `target`, `title`, `text` |
| Conteúdo HTTP | `http-content.json` | `SendMessageFromHttp`; UI escolhe Quick reply, Menu ou Carrossel |
| Conteúdo dinâmico | `raw-content.json` | `SendRawMessage`; MIME e valor livre, metadata |

O suporte final depende do canal: um conteúdo existir no Builder não comprova renderização idêntica no WhatsApp ou Blip Chat. [Referência oficial de mensagens interativas](https://help.blip.ai/hc/pt-br/articles/4474418203287-Criando-mensagens-interativas-no-WhatsApp).

## Navegação útil no Chrome

Controles BDS usam Shadow DOM. Um texto pode aparecer no snapshot mesmo dentro de menu fechado. Abrir o menu de três pontos antes de clicar em Áudio etc.; ele fecha após escolher. Para abas BDS, o elemento clicável observado é `div.tab_group__header__itens__item`, filtrado pelo texto da aba. Inspecionar DOM atual antes de reaplicar seletores.

No Monaco, `fill()` inseriu texto sem apagar o template. Usar foco, Ctrl+A, colagem e Ctrl+S, depois verificar código salvo/exportado. Título do bloco fica readonly até receber foco. Erro do seletor não prova falha geral do navegador.
