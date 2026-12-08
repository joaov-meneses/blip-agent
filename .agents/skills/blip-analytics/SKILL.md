---
name: blip-analytics
description: Obter e analisar relatórios Blip personalizados, mensagens ativas, dashboard, jornada, extrações e métricas de atendimento, com período, fonte e completude verificáveis.
---

# Relatórios e métricas

Leia `knowledge/guides/analytics.md` e selecione o tipo de relatório. Execute a consulta e entregue análise/dados quando solicitados, não apenas instruções para o usuário. Use `blip-commands` para transporte e `blip-desk` ou `blip-whatsapp` apenas quando a métrica exigir.

Resolva contrato/bot, relatório, período/fuso, filtros e unidade. Relatório personalizado exige definição + gráficos + dados das fontes; `/reports/{id}/charts` sozinho não fornece os valores. Preserve destinatário, parâmetros, fonte e paginação de cada endpoint.

Antes de concluir, verifique todas as páginas/continuações, dados ausentes, denominadores e comparabilidade. Não confundir evento, mensagem enviada/entregue/lida, contato e ticket nem somar taxas. Guarde somente dados necessários em `.local/reports/`; `action` pode conter conversa/telefone.

Entregue resultado, período/fuso, fonte, filtros, cobertura, achados e artefato solicitado. Hipótese de causa deve ser distinguida de tendência medida. Para extração autorizada, acompanhe job e confira arquivo; job criado não é relatório entregue. Quando faltar receita, investigue o recurso atual e registre o aprendizado conforme o procedimento comum.

## Padrão de tracking fornecido em 2026-10-05

Para instrumentar jornada, seguir `knowledge/guides/tracking-standard.md` e os dois modelos de `examples/tracking/`. Nome base vem do rótulo Figma sem sufixo; Exibição na entrada, Input na saída. Retorno local `true` da exibição não confirma analytics. Informar melhorias antes de modificar o modelo e respeitar decisão do usuário; nesta aplicação os modelos foram preservados exatamente.
