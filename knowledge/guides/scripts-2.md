# Scripts 2.0 no Builder

Fontes consultadas em 2026-09-21: [ação Executar script, Blip Help](https://help.blip.ai/hc/pt-br/articles/4474389817623-A%C3%A7%C3%A3o-Executar-script), [implementação oficial ExecuteScriptV2](https://github.com/takenet/blip-sdk-csharp/tree/494b32d30c9e68e4d86a01e92123de6b22bed85f/src/Take.Blip.Builder/Actions/ExecuteScriptV2). A primeira aponta para o PR 210; o código foi conferido no commit fixo acima. Não presumir que todos os contratos executam exatamente esse commit.

## Ação e execução

**Provided, 2026-11-19 — nomes e preparação de trackings:** variáveis novas do Builder usam `camelCase`, inicial minúscula, letras e números, sem underline. Para a preparação das trackings de API, agrupe a lógica em Executar Script 2.0. Preserve nomes públicos de campos do evento, como `request_id`, que são chaves nos extras e não variáveis do Builder.

**Provided, 2026-10-05:** gerar lógica específica, com helpers somente quando aquela ação realmente os utiliza; não replicar bibliotecas de utilitários em todos os scripts. Priorizar o componente nativo `ProcessHttp` para as requisições que ele cobre.

No refinamento da mesma data, o usuário determinou **`try/catch` envolvendo toda a execução da função `run`** e fontes legíveis: dois espaços, uma instrução por linha e blocos/loops/switches expandidos. O `catch` deve retornar erro compatível com o consumidor, sem sucesso fictício, stack ou dados sensíveis. Helpers podem propagar a exceção à função de entrada protegida. Conferir o fonte final entregue, inclusive quando ele vem de uma extensão de terceiros.

Para configurações JSON de recursos do roteador, usar `inputVariables: ["resource.flows"]`, receber o documento completo em um argumento, fazer `JSON.parse` (tratando ausência/JSON inválido) e então acessar `flows.consultaFlowId`. Não usar `resource.flows@consultaFlowId` em `inputVariables`: o usuário relatou erro nessa forma de entrada. Este é um padrão fornecido, ainda sem novo ensaio remoto nesta rodada; não afirmar que toda interpolação `@` da plataforma é inválida.

`type: "ExecuteScriptV2"`, `settings: {function:"run",source:"...",inputVariables:["input.content"],outputVariable:"resultado"}`. Nomes das variáveis de entrada vêm na ordem dos argumentos da função. **Provided, 2026-11-19:** cada parâmetro de `run` repete o nome da variável configurada quando ele é um identificador JavaScript válido, inclusive grafia e maiúsculas. Quando o nome qualificado contém ponto, manter o nome original em `inputVariables` e usar seu equivalente camelCase no código, por exemplo `contact.taxDocument` → `contactTaxDocument`. Nomes novos de contexto para tracking identificam a operação e a finalidade em inglês. Incluir o serviço quando a mesma operação aparece em serviços que compartilham contexto e usar números apenas para distinguir repetições no mesmo bot. Preparar URL, corpo e cabeçalhos com atribuições nomeadas em vez de tabelas de posições.

A versão antiga usa ES5 segundo o Help. V2 usa ClearScript/V8 e aceita funções assíncronas; não é Node.js nem navegador. Não presumir `require`, `process`, DOM, `window`, fetch nativo ou pacotes npm. As APIs hospedadas documentadas são `context`, `request`, `time` e auxiliares TimeSpan.

Retorno em `outputVariable`: strings ficam strings; objetos passam por serialização na implementação V2, e Promises são aguardadas. Entradas de contexto continuam sendo strings: usar `JSON.parse` quando o contrato da variável é JSON. O template textual do Portal ainda recomenda stringify genericamente; distinguir V1/V2 e confirmar o retorno na execução real. Evitar ambiguidade com retornos null/undefined: para apagar variável, usar delete explícito.

O SDK exige source e outputVariable. Tempo limite, heap e stack vêm da configuração do host; não transportar o limite antigo de 1.000 operações como se fosse limite de V2. Testes locais com mocks não substituem o runtime Blip.

## Adaptação de modelos externos

- Preservar `ExecuteScript` V1 quando atende ao caso. Para lógica nova que precisa de async/APIs hospedadas ou recursos modernos, avaliar V2; não converter automaticamente todos os scripts nem criar scripts para substituir condições nativas.
- Manter uma função de entrada `run`, com os parâmetros na ordem de `inputVariables`; helpers só quando necessários. Usar retornos antecipados para simplificar validações, mantendo blocos expandidos. Object Calisthenics não é requisito universal do Builder nem motivo para acrescentar classes/camadas a uma ação curta.
- Preferir comentários curtos que expliquem intenção/regra de negócio. Não introduzir JSDoc, TODOs genéricos ou reformatações em modelos que o usuário mandou preservar literalmente.
- Passar valores como argumentos; usar template string com `{{variavel}}` dentro do fonte não faz escaping de dados, crases ou `${...}`. Não tratar essa interpolação como substituto seguro de `inputVariables` para dados variáveis. A restrição de `@` vale para todas as entradas de script, conforme correção de 2026-10-19.
- Identificar o contrato de cada argumento antes de fazer parse; depois do parse de JSON esperado como objeto, conferir não nulo e não array. Não converter ausência em `"undefined"`/`"null"`; não usar coerção por truthiness que apague `0`/`false` válidos.
- Proteger a execução inteira de `run`, incluindo persistência e `await`. Tratar falha de escrita sem retornar sucesso; uma sequência de `setVariableAsync` não é transação. Não inferir rollback do fato de haver `try/catch`.
- O simulador `request/context/time/TimeSpan` da origem é uma implementação didática, não o host Blip. Não importar `moment`, classes `export`, APIs Node/browser ou copiar seu `fetch`/tratamento de erros ao Builder. Não depender de `console.log` como saída de uma ação; devolver resultado pelo contrato existente, sem dados sensíveis.
- Manter a distinção de serialização V1/V2 já documentada. A regra genérica de stringify da origem não invalida o retorno direto de objeto observado em V2. Não analisar uma segunda vez um retorno já objeto nem serializá-lo duas vezes.

Para HTTP dentro de script, continuam valendo a preferência por `ProcessHttp` quando suficiente e body explícito nos POSTs. Configuração ou biblioteca de exemplo não altera esses padrões.

## Contexto assíncrono

```javascript
async function run(payloadText) {
  try {
    const payload = JSON.parse(payloadText || '{}');
    await context.setVariableAsync('labValue', { value: payload.value || '' });

    const value = JSON.parse(await context.getVariableAsync('labValue'));
    await context.deleteVariableAsync('labValue');

    return { ok: true, value: value.value };
  } catch (error) {
    return { ok: false, error: 'script_error' };
  }
}
```

`setVariableAsync(nome, valor, TimeSpan.fromMinutes(5))` aceita expiração. Objetos são serializados. A referência descreve ausência como string vazia, mas **o teste real do laboratório retornou null**: `typeof deleted === "object"` e `String(deleted) === "null"` após delete. Portanto, tratar `value == null || value === ""` antes do parse e não assumir sempre string. O exemplo completo testado está em `examples/scripts/script2-context.js`.

## HTTP dentro de script

```javascript
async function run(url, token) {
  try {
    const response = await request.fetchAsync(url, {
      method: 'GET',
      headers: { Authorization: 'Bearer ' + token, Accept: 'application/json' }
    });

    if (!response.success) {
      return { ok: false, status: response.status };
    }

    return { ok: true, data: await response.jsonAsync() };
  } catch (error) {
    return { ok: false, error: 'transport_or_response_error' };
  }
}
```

Exemplo documental, não executado contra API externa nesta investigação. Só preencher URL/token de destino autorizado. Preferir ProcessHttp quando facilita status/corpo e tratamento no diagrama; V2 é útil para lógica assíncrona combinada.

`fetchAsync` oferece `method`, `headers` e `body`; objetos no body são serializados pelo host. Resposta tem `status`, `success` (2xx), `body` string, `headers`, `jsonAsync()` e `getHeader(nome)` que retorna array ou null no código consultado. Não tratar HTTP 400/500 como sucesso só porque a Promise resolveu. Falha de transporte pode lançar exceção. A implementação acrescenta cabeçalhos de identidade do bot, usuário e estado: considerar isso ao escolher o destino.

## Datas

Preferir `time.parseDate(texto,{format,culture,timeZone})` para texto sem offset; `new Date(texto-sem-fuso)` pode assumir o fuso do servidor. `time.dateToString(data,{format,timeZone})` usa formatos .NET, por exemplo `yyyy-MM-dd`. O padrão documentado preserva frações e offset. `LocalTimeZoneEnabled` e `builder:#localTimeZone` não tornam todas as operações JS locais automaticamente; só alguns métodos de Date são adaptados.

`time.sleep(ms)` consome tempo da ação; não usar como agendamento. O exemplo de datas no artigo contém uma chave ausente, e o exemplo de getVariable repete setVariable: validar exemplos contra a implementação em vez de copiá-los literalmente.

## Erros: duas camadas

O SDK de V2 define `captureExceptions` e `exceptionVariable` em settings. Já a UI observada associa “Ativar fluxo com erro presente” a **`action.continueOnError`**. Não afirmar que essa chave visual é a mesma opção interna do V8. Na amostra salva, o toggle ficou desativado. Ao usar qualquer estratégia, inicializar o resultado/erro e impedir que valor antigo do contexto passe por sucesso após falha.
