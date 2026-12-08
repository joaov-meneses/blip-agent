# Construção e manutenção de fluxos

Esta é uma orientação de trabalho, não um schema oficial completo do JSON Builder.

## Projeto conversacional

Cada bloco precisa de finalidade, dados de entrada, saída e condição de avanço. Separar saudação/menu, coleta, consulta externa, confirmação, exceção, atendimento e finalização quando essas etapas têm comportamento próprio. Reutilizar subfluxos somente quando o contrato de entrada/saída for claro.

Ao integrar API: especificar URL/método autorizados, cabeçalhos, timeout, esquema de resposta e falhas. Não encaminhar conteúdo de uma resposta externa diretamente a uma operação sensível. Validar dados, separar mensagem ao usuário do diagnóstico e instrumentar eventos sem dados pessoais desnecessários.

## Estado e variáveis

Identidade do contato, bot atual, fluxo/subfluxo e contexto do roteador afetam onde uma variável é resolvida. Não usar `/contexts/{identity}/stateid%400` universalmente: a referência inclui estado por flow ID e contexto de subfluxo. Buscar `Change user state`, `Get user state` e `Change subflow context of user` antes de modificar sessão.

Configuração, variável de contexto, propriedades de contato e recurso persistido cumprem papéis diferentes. Documentar nome, tipo, origem, escopo e fallback de cada variável criada. Ler JSON externo defensivamente e preservar strings quando um identificador puder ter zeros à esquerda.

## Fluxo existente

Começar por exportação/backup real. IDs de blocos, actions, condições, metadados visuais, configurações e dependências devem ser preservados quando não fazem parte da alteração. Formato de exportação, documento de trabalho e runtime podem divergir. Não gerar um schema imaginário alegando ser importável.

## Validação

Verificar entradas e condições, referências a blocos existentes, caminhos de falha e retorno do humano. Testar input inesperado, dados vazios, API lenta/indisponível e nova conversa/retomada. Antes da publicação, comparar mudanças e confirmar que não há edição concorrente. Usar a skill `blip-publish` para ativação.

Fontes: [Builder](https://docs.blip.ai/#builder), [importação/exportação no Builder](https://help.blip.ai/hc/en-us/articles/4474433224087-How-to-import-a-bot-flow-in-Builder), [subfluxos](https://help.blip.ai/hc/pt-br/articles/14564964082455-Como-os-subfluxos-funcionam).
