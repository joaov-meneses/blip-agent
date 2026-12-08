# WhatsApp Flows — contrato de integração com o Builder

## Formulário, mensagem e retorno

Tratar três contratos separadamente:

1. **Flow JSON da Meta:** telas, componentes, dados e ações do formulário. Não é o mapa `flow` do Builder.
2. **Mensagem de abertura:** `interactive.type: "flow"`, identificação do formulário, modo, ação inicial, tela e dados. Preservar o wrapper/MIME funcional do canal na origem; o objeto interno do exemplo não determina sozinho o envelope Blip.
3. **Resposta no Builder:** envelope de `input.message`, metadata, JSON de resposta, correlação com a solicitação e mapeamento dos campos recebidos.

Os nomes `flowPayload`, `flowInteractive`, `isValidInput` e `flowData` ajudam a separar responsabilidades, mas não obrigam criar scripts, variáveis ou blocos com esses nomes. Dois blocos de envio/leitura são uma possibilidade; preservar a arquitetura real e usar condições nativas quando bastarem.

## Abertura e navegação

- Resolver o `flow_id`, modo, tela inicial e dados a partir da configuração real. Em arquitetura com roteador, manter IDs e demais valores de negócio nos recursos JSON do roteador; receber o recurso inteiro no script. `config.flowId` e `config.simulacaoEtapa2FlowId` são nomes do exemplo, não campos obrigatórios da plataforma.
- Distinguir `flow_id` (formulário) de `flow_token` (correlação da solicitação). Preservar a estratégia de token do fluxo; quando a jornada exige distinguir tentativas/retornos tardios, comparar com o token esperado. Não substituir esse token por um ID constante do formulário. Não tratá-lo como autenticação nem registrá-lo em tracking.
- Conferir o contrato de `flow_action`: a receita `navigate` informa tela/dados de abertura; uma integração `data_exchange` requer o contrato real do endpoint. Não instalar endpoint em formulário estático só por causa do modelo.
- Fazer corresponder chaves/tipos de `flow_action_payload.data` a `screens[].data`. `__example__` serve à prévia; não fornece dados de execução. Transmitir explicitamente os dados necessários entre telas.
- Distinguir `${form.campo}` (campo da tela), `${data.campo}` (dado recebido) e `{{variavel}}` (Builder). Referência a outra tela ou expressão composta depende da versão suportada; validar no schema usado pelo alvo.
- Mapear o **payload da ação de conclusão** para as variáveis do Builder. O `name` do componente identifica o campo, mas a chave enviada pode ser renomeada no payload. Não presumir igualdade automática entre esses nomes.
- Conferir caminhos normais, ramificações e término. `navigate`, `complete`, `data_exchange`, `update_data` e `open_url` têm funções diferentes; usar somente ações/propriedades aceitas na versão e no componente efetivos.
- Preservar título/fraseologia e tracking da jornada. Antes do envio, manter typing nativo de 1000 ms. Esperas e reexibição seguem a especificação real; `0:7` é apenas o prazo do exemplo, não padrão do projeto.

## Recepção e persistência

1. Não tratar toda entrada como resposta de Flow. Distinguir mensagem, timeout e retorno de formulário antes de acessar campos.
2. Receber `input.message` inteiro e fazer o parse protegido. Conferir objeto não nulo e não array, metadata e a chave `#wa.interactive.nfm_reply.json_response` no contrato observado. Variantes de envelope só são suportadas quando fornecidas/observadas; não inventar equivalência entre formatos.
3. Fazer parse da resposta e conferir seu tipo. JSON sintaticamente válido como `null`, array, número ou string não basta quando o consumidor espera um objeto.
5. Mapear explicitamente payload → contexto/lead/contato. Não converter `null`/`undefined` em texto com `String(value)` antes de avaliar ausência; preservar `0` e `false` quando forem valores válidos. Campos opcionais/condicionais não viram obrigatórios por um laço genérico.
6. Persistir apenas depois das verificações aplicáveis. Em V2, aguardar operações assíncronas e manter toda a execução em `try/catch`. Várias escritas não formam uma transação: falha intermediária pode deixar dados parciais; não retornar sucesso nesse caso.

## Versão, componentes e verificação

O arquivo fornecido cita Flow JSON `7.3`, protocolo de dados `3.0` e tabelas de limites/compatibilidade. São referências fornecidas, não afirmações de versão mais recente. Não atualizar ou rebaixar formulários automaticamente. Antes de usar componente/propriedade ou limite numérico, conferir a documentação oficial atual da Meta e a validação do alvo. Manter a distinção entre versão do Flow JSON, protocolo do endpoint e versão da mensagem interativa.

Usar `draft` somente quando adequado ao teste autorizado e `published` ao formulário publicado correspondente. Alterar `mode` não publica o formulário. A gestão pode ocorrer pelo canal autorizado disponível, inclusive Blip quando a operação estiver documentada; não restringir toda gestão ao WhatsApp Manager.

Verificar localmente abertura com dados, transmissão entre telas, conclusão, entrada de texto livre, metadata ausente, JSON inválido, retorno `null`, token incorreto/antigo e falha de persistência. Testar apenas as regras aplicáveis à jornada. Registrar separadamente análise local, validação Meta, envio autorizado e conversa real; uma delas não comprova as demais.
