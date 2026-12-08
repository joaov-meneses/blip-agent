# Organização, IDs e navegação nativa do Builder

## IDs e tipos

- Blocos comuns usam UUID, sem IDs semânticos inventados como `consulta_form` ou `ir_humano`. Os identificadores nativos `onboarding`, `fallback` e `welcome`, quando presentes na origem, permanecem nativos. Nomes legíveis pertencem a `$title`.
- Migrar ID implica atualizar chave em `flow`, `id`, destinos e valores de contexto que realmente guardam ID de estado. Não substituir palavras iguais em eventos, `lead.stage` ou observações de negócio. Registrar mapa de migração privado.
- É padrão do projeto solicitado pelo usuário; não afirmar que todo runtime Blip rejeita strings não UUID. O compilador/importador remoto não foi ensaiado nesta revisão.

## Organização e decisões

- **Padrão vigente, provided em 2026-11-11:** todo layout criado ou reorganizado no Builder segue uma árvore de cima para baixo. Alinhe o caminho principal na vertical, abra as bifurcações para a esquerda e para a direita junto à decisão e reúna os caminhos abaixo dos ramos que convergem. Mantenha erros, retornos e coleta alternativa perto da etapa que os aciona. Dê espaço próprio às regiões auxiliares à direita.
- **Espaçamento por cartão:** posicione o próximo bloco a partir da borda inferior do anterior, somando uma margem curta. Em uma junção, use a borda inferior mais baixa entre os predecessores relevantes. Meça ou estime a altura considerando a quebra do título, as fileiras de tags, os indicadores de extensões e outros conteúdos que ocupem espaço no cartão. Dê folga adicional onde passam conexões ou se abrem bifurcações. Evite uma grade com passos fixos, mesmo quando os cartões têm a mesma largura.
- Usar `[GO TO] Destino` próximo da origem para retomadas/saídas distantes. É um bloco padrão com saída padrão para o destino, sem fraseologia nem espera. Os exports fornecidos incluem entrada com bypass; isso não autoriza colocar input em Exceções. Ações simples de captura/limpeza são justificadas quando necessárias ao salto.
- Usar `[REDIRECT] Serviço` separado da verificação/preparo. Bloco de Redirect sem decisão de saída, script ou espera; retorno padrão para Início. Obter endereço diretamente por recurso/interpolação nativa quando só precisa de uma propriedade, sem script dedicado de parse.
- Comparações simples, seleção de menu e classificação a partir de valores já interpretados ficam em condições de saída ou condições de ações nativas. SetVariable aplica valores fixos ou interpolações seguras. Não gravar JSON concatenado sem escaping só para substituir um script necessário.

## Exceções

- Exceções continua técnico, `$contentActions: []`, guardando o estado anterior. Cascata separada discrimina inatividade, #SAIR e resposta inesperada por condições nativas.
- Reutilizar as mensagens, destinos e réguas da jornada alvo; não copiar serviços, perguntas, contadores de spam ou menus de outra jornada sem requisito aplicável.
- Adaptação local não exige criar um subbot de Exceções nem conhecer o endereço do serviço de referência. Integração externa só quando explicitamente solicitada e com destino resolvido.
