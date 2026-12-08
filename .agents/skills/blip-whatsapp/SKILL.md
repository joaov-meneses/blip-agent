---
name: blip-whatsapp
description: Trabalhar com mensagens, templates, campanhas e WhatsApp Flows via Blip sem confundir o Flow da Meta com o fluxo do Builder.
---

# WhatsApp

Determine se o pedido é mensagem de sessão, template, campanha, mídia, identidade ou WhatsApp Flow. Pesquise a referência atual da Blip e, para regras de canal, a documentação oficial vigente; regras comerciais e janelas podem mudar.

WhatsApp Flows usa `postmaster@wa.gw.msging.net` e URIs `/whatsapp-flows...` nos exemplos fornecidos. Builder usa outros documentos. O `pm-196` publica um WhatsApp Flow apesar de `method: get`; classifique pelo efeito.

Para criar, revisar ou integrar formulário ao Builder, leia `knowledge/guides/whatsapp-flows-builder.md`: distingue Flow JSON, mensagem de abertura e resposta; cobre contrato de dados, payload de conclusão, metadata, token e persistência. A referência `agent.md` incorporada em 2026-11-13 não fixa versão Meta, quantidade de blocos, timeout ou nomes de configuração. Não substituir token de correlação por `flow_id`, modelos de tracking por TrackEvent ou tags Addons por listas fixas do exemplo.

Antes de enviar mensagens/campanhas, verifique destinatários explicitamente autorizados, idioma/template, parâmetros e bot/canal. Não dispare para contatos da collection como teste. Em laboratório use somente destinatário de teste identificado no pedido. Quando o pedido é documentação, gere payload sem executar.

Não presumir que identificador é número de telefone; o Portal observado avisa sobre Usernames/BSUID/novos IDs. Preserve a identidade retornada pela API e confirme os campos requeridos do endpoint atual.

## Dados de abertura e confirmação de WhatsApp Flows

- Listas configuradas em recursos do roteador devem chegar no `flow_action_payload.data` da mensagem de abertura, com declaração correspondente em `screens[].data` e `data-source` referenciando o array (`${data.segmentos}`). Receber `resource.segmentos` inteiro no script, fazer `JSON.parse` e usar `opcoes`; não duplicar a lista como conteúdo fixo do dropdown. `__example__` é dado de preview, não abastece o formulário em execução. Validar opções e transmitir chaves/tipos esperados pela tela inicial.
- Orientação longa do campo pode ser `TextBody` antes do `TextArea`; exemplo pode ser `helper-text` (até 80 caracteres na referência SDK consultada). Não usar `init-value` como placeholder, pois vira valor preenchido e pode ser enviado como resposta. Não inventar propriedade `placeholder` ausente do modelo consultado; explicar a adaptação visual quando solicitada.
- Conferir o contrato de cada navegação: `${form.campo}` para valor digitado na tela e `${data.campo}` para valor recebido. O payload da tela anterior deve transmitir os campos declarados na próxima. `init-values` precisa apontar para o nome real do campo e receber o telefone no momento da abertura.
- Para exibição simples de confirmação, usar rótulo estático e referência dinâmica inteira no `text` do valor, por exemplo `TextCaption: Nome` + `TextBody: ${data.nome_completo}`. Não tratar texto comum como `Nome: ${data.nome_completo}` como interpolação garantida. Se concatenar, confirmar a sintaxe de expressão suportada pela versão Meta. A captura fornecida pelo usuário em 2026-10-05 exibiu a string comum literalmente.
- Resolver o telefone na inicialização e antes do envio; escolher o primeiro candidato válido, preservando o número digitado pela pessoa. A FAQ oficial consultada em 2026-10-05 apresenta `contact.waId` e, em outro trecho, `contact.whatsAppWaId`, além de `contact.phoneNumber`. Esses campos podem não fornecer PN; também conferir `contact.cellPhoneNumber`. Fallback legado só é admissível quando a identidade inteira é PN numérico qualificado no domínio WhatsApp conhecido, nunca GUID/BSUID ou remoção indiscriminada de caracteres de um identificador. Sem PN, coletar no campo editável. Disponibilidade dos aliases no bot requer verificação real.
- Validar localmente uma mudança no recurso, telefone conhecido/ausente, edição do telefone, transmissão entre telas, valores de confirmação e retorno completo. Isso não comprova renderização no WhatsApp; registrar o preview/ensaio remoto quando realizado.

Para publicação de WhatsApp Flow, conferir estado e restrições de edição no artigo oficial antes de publicar. Para mídia, diferenciar URL de upload, envio do arquivo e URI utilizável na mensagem; não persistir links temporários como credenciais duradouras.

## Resposta rápida do Builder
