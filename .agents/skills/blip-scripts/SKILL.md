---
name: blip-scripts
description: Escrever, migrar e diagnosticar ações ExecuteScript e ExecuteScriptV2 do Blip Builder, incluindo async, contexto, HTTP, datas e serialização.
---

# Scripts no Builder

Leia `knowledge/guides/scripts-2.md` e somente a seção necessária. Para o formato da ação no export, consulte `knowledge/guides/builder-json.md`; para referência executável, `examples/scripts/script2-context.js` e o fluxo de laboratório gerado.

Identifique `ExecuteScript` versus `ExecuteScriptV2`, variáveis de entrada na ordem dos argumentos, tipo dos dados, outputVariable e fase da ação. Não presumir APIs Node/browser em V8 hospedado. Contexto preenchido é string; JSON precisa de parse conforme contrato. Ausência retornou **null** no teste real de getVariableAsync, apesar de a referência mencionar string vazia; tratar ambos. V2 serializou objetos e aguardou Promises no laboratório; confirme o caso usado no ambiente alvo.

Ao adaptar modelos fornecidos, consultar **Adaptação de modelos externos** em `knowledge/guides/scripts-2.md`. Manter V1 compatível; avaliar V2 para capacidades modernas/assíncronas sem migrar automaticamente scripts existentes. Usar guard clauses quando simplificarem e comentários curtos sobre a intenção. Bibliotecas simuladoras não são APIs do host nem devem ser embutidas nas ações. Preferir argumentos a interpolação direta de dados no código; não exigir stringify de todo retorno V2.

## Retorno JSON nativo (provided, 2026-11-18)

## Padrões fornecidos pelo usuário (2026-10-05)

- Manter scripts curtos e específicos. Preferir apenas `run` quando isso basta; declarar helpers somente quando necessários àquela ação. Não copiar validadores, normalizadores e parsers não utilizados para todos os scripts.
- Toda função de entrada (`run`) deve envolver sua execução em `try/catch`, inclusive `await` e operações de contexto. Capturas restritas ao `JSON.parse` não substituem a proteção da execução inteira. No `catch`, retornar uma falha controlada compatível com o consumidor (`ok:false`, `valid:false`, `kind:'invalid'`, `ready:false` etc.), sem sinalizar sucesso nem expor segredos, dados pessoais ou stack. Preferir erro explícito e caminho de recuperação para exceções inesperadas.
- Formatar com dois espaços, instruções em linhas separadas, blocos/loops/switches expandidos e separação de grupos lógicos. Não entregar fonte minificada ou várias instruções comprimidas numa linha; conferir o código renderizado no JSON/arquivo `.js`, e não apenas a lógica do gerador.
- Compatibilidade com a validação relatada em 2026-10-06: manter o cabeçalho `function run(var1, var2, var3)` em uma linha, sem comprimir o corpo. Conferir quantidade **e ordem** dos parâmetros com `settings.inputVariables` usando análise JavaScript, não apenas regex. A quebra de linha como causa do aviso permanece hipótese sem reprodução remota; não afirmar restrição universal do runtime. Preservar literalmente os modelos de tracking fornecidos.
- Preferir `ProcessHttp` para chamadas que a ação nativa atende; separar preparo de URI/body, chamada HTTP e interpretação de status/resposta. Não usar `request.fetchAsync` por conveniência quando o componente original cobre o caso.
- Configurações agrupadas vêm dos recursos JSON do roteador. Em `settings.inputVariables`, usar **`resource.nomeDoRecurso`** (por exemplo `resource.flows`), receber o JSON como argumento e fazer `JSON.parse` com tratamento de ausência/JSON inválido. Selecionar o campo dentro do código após o parse.
- **Não usar `resource.nomeDoRecurso@campo` como variável de entrada de script.** O usuário relatou falha dessa forma na entrada do runtime. Não confundir essa restrição com interpolações em mensagens/ações; para scripts deste projeto, transmitir sempre o recurso inteiro.
- O refinamento fornecido em 2026-10-19 estende essa regra a **qualquer `@` em `settings.inputVariables`**, inclusive `input.message@id`: receber o objeto inteiro e acessar a propriedade após parse protegido. Não alterar usos nativos de `@` em condições/mensagens por causa disso.

Use APIs documentadas `context.*Async`, `request.fetchAsync`, `time.*`; trate falhas de transporte, status não-2xx, JSON inválido e ausência de variável. Datas sem offset exigem fuso explícito. Não converter automaticamente o toggle `continueOnError` da ação em `captureExceptions` do engine. Evite resultado antigo em caminhos de erro.

## Padrão de tracking fornecido em 2026-10-05

Preservar modelos de `examples/tracking/exibicao.json` e `input.json` literalmente: fonte, formatação, schema, entradas/saídas, condições e helpers. Cada cópia muda apenas `$id`. São exceções autorizadas a `ProcessHttp`, dois espaços e minimização. Exibição na entrada, Input na saída. `routerKey`/`blipUrl` são recursos texto; não adicionar JSON/parse ou `@campo`. Informar melhorias antes; o usuário recusou adicionar `await` e mapear números nesta aplicação. Ler `knowledge/guides/tracking-standard.md`.
