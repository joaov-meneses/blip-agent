# Exceções, mensagem genérica e retorno dinâmico

1. **Exceções** permanece técnico: `$contentActions: []`, sem fraseologia, input, espera ou sugestões.
2. Na entrada de Exceções, usar SetVariable para salvar `{{state.previous.id}}` em uma variável de contexto, por exemplo `previousStateId`. O ID pertence ao bloco que veio antes de Exceções, não ao nome do bloco.
4. Nesse bloco, usar destino variável `{{previousStateId}}`, com `typeOfStateId: "variable"`. Não ler novamente `state.previous.id`: depois da transição ele aponta para Exceções.

**documented:** [Variáveis do Builder](https://help.blip.ai/hc/pt-br/articles/4474417686039-Vari%C3%A1veis-do-Builder) define `state.previous.id`. [Destino por variável](https://help.blip.ai/hc/pt-br/articles/6330904279319-Como-configurar-um-bloco-de-destino-por-vari%C3%A1vel) exige um ID existente. ID ausente, vazio ou inválido não garante retorno; verificar o runtime do alvo.

**documented, Redirect:** [Redirecionamento entre subbots](https://help.blip.ai/hc/pt-br/articles/5426507201303-Como-funciona-o-redirecionamento-entre-subbots) orienta não aguardar input no bloco de transferência e usar Início na saída padrão para quando o serviço devolver ao subbot. Falta de destino configurado deve ter condição de erro explícita.

## Evitar ciclos na saída para Finalização

**provided:** na versão fornecida `prdcaptacao13 (11).json`, a segunda mensagem inesperada encaminhada a Exceções deve seguir para a verificação de horário, mensagem de transbordo e ATH. A primeira mantém a recuperação existente. A contagem é acumulada entre etapas da conversa e reinicia em Início; não confundir com duas falhas de integração ou uma visita repetida a Exceções pelo mesmo input.
