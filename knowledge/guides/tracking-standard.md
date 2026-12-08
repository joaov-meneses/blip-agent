# Tracking de jornada — padrão fornecido pelo usuário

Fonte: instruções, modelos e confirmações de 2026-10-05. Padrão do projeto, não regra universal da Blip.

## Nome e fase

- `Track "Exibicao"` em `$enteringCustomActions` do bloco de mensagem; `Track "Input"` em `$leavingCustomActions` do bloco que aguarda entrada. Este último resolve seleção/inesperado; não duplicar com outras trackings.
- Blocos técnicos sem rótulo no desenho (API, planilha, decisões, retomadas) mantêm nome técnico e não recebem jornada, conforme resposta explícita. Mensagens sem fonte devem ser removidas. Mensagens comprovadas sem rótulo analítico mantêm a pendência do nome, sem categoria inventada.

## Modelos exatos

| Modelo | Entradas, na ordem | Saída |
|---|---|---|
| [Exibição](../../examples/tracking/exibicao.json) | `resource.routerKey`, `random.guid`, `state.name`, `resource.blipUrl` | `exhibitionTracking` |
| [Input](../../examples/tracking/input.json) | `resource.routerKey`, `random.guid`, `state.name`, `input.content`, `contact.identity`, `resource.blipUrl` | `inputTracking` |

Clonar alterando somente `$id` para unicidade. Preservar literalmente fonte, formatação, título da ação, schema, entradas/saídas e condições. Informar melhorias antes de implementar; respeitar a decisão de preservação. O usuário recusou adicionar `await` à Exibição e mapear respostas numéricas nesta aplicação.

Essa autorização prevalece sobre preferências gerais por `ProcessHttp`, dois espaços e minimização. Os modelos usam `ExecuteScriptV2`, `request.fetchAsync`, sua formatação e `try/catch`. POSTs contêm envelopes reais; não substituir por `{}`. Não mudar helpers, normalização, histórico, transporte ou retornos silenciosamente.

## Recursos

Dois recursos de **texto no roteador**, porque os argumentos são strings diretas:

- `routerKey`: valor completo do header Authorization do roteador, incluindo seu prefixo. Nunca persistir chave real em exemplos/docs.
- `blipUrl`: URL base HTTP do ambiente, sem `/commands`; o script acrescenta o caminho.

Não agrupar em JSON nem usar `resource.nome@campo`, pois exigiria alterar o modelo. Confirmar acesso aos recursos no subbot. A chave do roteador é o principal das chamadas; acesso às threads e envio analítico exigem ensaio real autorizado.

## Comportamento preservado

- Exibição: categoria `<base normalizada> exibicao`, ação `Exibicao`. Dispara sem `await` e retorna `true`; isso não comprova aceitação remota.
- Input vazio não produz eventos. Demais inputs consultam `/threads/<contact.identity>?refreshExpiredMedia=true&$take=5`, procurando mensagem enviada mais recente com opções (select, botões ou lista WhatsApp).
- Sem menu: `<base> input`, ação igual ao conteúdo. Seleção por título normalizado: `<base> selecao`, ação com título original. Sem correspondência: seleção `Input inesperado` e evento adicional `<base> input inesperado` com conteúdo original.
- `1` não é convertido em título; só corresponde se a opção tiver esse texto. Menu anterior entre as cinco mensagens pode influenciar campo livre/formulário. Não corrigir a heurística ou acrescentar caminhos de negócio automaticamente.

## Verificação

Comparar cópias com modelos, excluindo apenas `$id`; conferir unicidade, fase, nomes e remoção de categorias antigas. Exercitar vazio, seleção, inesperado, ausência de menu, formatos WhatsApp e falha de histórico. Distinguir construção de envelope/teste offline de evento realmente lido no analytics.

Confirmação do usuário em 2026-10-05: prefixar **somente integrações de negócio**. Chamadas de API usadas exclusivamente por tracking não tornam o bloco `[API]`. Sheets usa `[SHEETS]` e IA usa `[GPT]`, sem prefixo `[API]` adicional pelo transporte HTTP. Não criar integrações só para aplicar rótulos. Em bloco de mensagem que também executa integração de negócio, manter o prefixo do negócio e o nome base da fonte; os modelos exatos de tracking continuam intactos.
