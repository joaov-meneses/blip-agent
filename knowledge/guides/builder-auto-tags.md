# Tags técnicas do Blip Addons

## Padrão adotado pelo projeto

**provided, 2026-10-06:** o usuário determinou que as tags coloridas de ações/conteúdos sigam exatamente o padrão do Blip Addons, usando o export `prdcaptacao13 (3).json` como referência atual. Preservar grafia, cor, estrutura e associação ao conteúdo real. Não traduzir rótulos para nomes descritivos: o exemplo citado como “Merge Context” está serializado como **`MergeContact`**; os scripts têm **`ExecuteScript`** e **`ExecuteScriptV2`**, com cores diferentes.

Essas tags técnicas ficam em `$tags`. Os prefixos de negócio `[API]`, `[SHEETS]` e `[GPT]` continuam em `$title`; são padrões distintos e devem coexistir. As cores das tags não autorizam recolorir o fundo/forma dos blocos. Ao resetar aparência, preservar as tags técnicas do Addons; não removê-las como etiquetas decorativas.

## Estrutura exata

**documented — código local analisado:** Blip Addons 1.3.9, extensão `gindjfmlebfgccocnjfeobedgeglpoeb`, módulos `Features/AutoTag/Constants.ts`, `tagsHandler.ts` e `Utils.tsx` no bundle `js/content.js`. A paleta sanitizada está em `examples/builder-catalog/blip-addons-auto-tags.json`. A estrutura criada é:

```json
{
  "id": "blip-tag-<uuid>",
  "label": "SetVariable",
  "background": "#FF4A1E",
  "canChangeBackground": false
}
```

Preservar IDs das tags existentes quando ainda correspondem ao conteúdo. Para tags novas, gerar UUID exclusivo com prefixo `blip-tag-`; não reutilizar os IDs do exemplo. Preservar campos desconhecidos de tags da origem. Não adicionar `color`, `textColor` ou outros campos inventados.

## Paleta

Os nove primeiros tipos abaixo foram fornecidos no export, com cores iguais aos defaults do plugin. Os demais são defaults identificados no código local, não exemplos presentes nessa jornada.

| Rótulo exato | `background` | Referência |
|---|---|---|
| `SetVariable` | `#FF4A1E` | Export e plugin |
| `MergeContact` | `#FF1E90` | Export e plugin |
| `SendMessage` | `#EE82EE` | Export e plugin |
| `ExecuteScript` | `#FF961E` | Export e plugin |
| `ExecuteScriptV2` | `#FFB74D` | Export e plugin |
| `ProcessCommand` | `#FC91AE` | Export e plugin |
| `ProcessHttp` | `#7762E3` | Export e plugin |
| `TrackEvent` | `#61D36F` | Export e plugin |
| `UserInput` | `#000000` | Export e plugin |
| `ManageList` | `#1EDEFF` | Default do plugin |
| `Redirect` | `#1EA1FF` | Default do plugin |
| `ProcessContentAssistant` | `#6B6B6B` | Default do plugin |
| `ForwardMessageToDesk` | `#8AAC44` | Default do plugin |
| `ForwardToDesk` | `#5c9e70` | Default do plugin |

O plugin consulta `Settings.personalTags` e respeita `isActive`; os defaults não provam a configuração personalizada atual do navegador. A referência explícita do usuário/export prevalece para o projeto. Não substituir silenciosamente cores personalizadas da origem por defaults, nem inventar paleta para tipo ainda sem referência.

## Associação e ordem no código analisado

1. As ações de entrada e depois as de saída são reunidas; os tipos são deduplicados preservando a primeira ocorrência. Cada tipo configurado/ativo recebe uma tag, sem repetir por quantidade de ações.
2. O plugin examina o **primeiro wrapper com `action`** em `$contentActions`. Se for `SendMessage`, adiciona a tag `SendMessage`. O indicador Digitando também tem esse tipo, portanto a tag não é exclusiva de fraseologia. Não inventar tag separada `Typing` ou `SendRawMessage`.
3. Para a primeira entrada encontrada, adiciona `UserInput` quando `input.bypass` for falso. Entrada com bypass não recebe essa tag.
4. A atualização do plugin conserva tags cujo rótulo não pertence a `personalTags` e recria as tags técnicas; gera novos IDs nessa recriação. Nas edições locais, conservar os IDs existentes sempre que possível, mantendo o mesmo padrão visual/conteúdo e sem provocar duplicatas.

Não deduzir tags pelo nome do bloco, pelo texto do script ou por chamadas HTTP dentro do código: usar os tipos reais de ações. Exemplo: tracking em `ExecuteScriptV2` gera a tag desse tipo; não gera `ProcessHttp` sem ação nativa correspondente. Não completar a lógica do plugin por aproximação: a verificação do primeiro conteúdo não equivale a procurar todas as mensagens. Blocos especiais/protegidos e casos sem input precisam ser preservados e analisados separadamente; não executar o código original indiscriminadamente, que acessa `inputAction.input` sem guarda.

## Uso e limites

Nas próximas edições, partir do export mais recente do usuário, preservar suas tags, e acompanhar mudanças reais em ações/conteúdos com as tags correspondentes. Não aplicar uma remoção global de `$tags` ao resetar cores. Quando o pedido é apenas adotar/documentar esse padrão, não regravar o fluxo nem corrigir tags ausentes por conta própria.
