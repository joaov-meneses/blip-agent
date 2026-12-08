# Executar um pedido Blip

Procedimento comum aos perfis e skills. As regras de escopo e proteção de dados ficam em `AGENTS.md`; os procedimentos de cada recurso ficam na respectiva skill. Este documento não concede acesso nem substitui a autorização do pedido.

## Do pedido ao resultado

1. Identifique resultado, contrato, bot/serviço e se o pedido é consulta, geração local ou alteração. Reaproveite dados já fornecidos e o contexto autenticado. Pergunte somente pelo dado indispensável que realmente falta; não peça chave se o Portal disponível já permite a operação.
2. Localize a operação com `python scripts/resolve_task.py "pedido" --limit 3` ou `knowledge/INDEX.md`. Leia a skill principal e somente os complementos necessários. O catálogo é um localizador, não uma autorização ou executor.
3. Busque a referência específica com `scripts/search_knowledge.py`. Separe operação documentada, captura observada, código analisado e execução comprovada. `knowledge/STATUS.md` aponta lacunas. Ausência de uma operação no catálogo não significa que a Blip não a tenha.
4. Escolha transporte pelo procedimento abaixo. Registre alvo e principal efetivo (bot, usuário ou sessão do Portal); mudar HTTP para SDK não muda os direitos concedidos pelo servidor.
5. Execute o que estiver autorizado. Em alteração, preserve estado anterior e compare o candidato; em relatório, resolva período, fuso, fonte e paginação. Aproveite scripts prontos pelo seu propósito e limites. Se o runner existente não cobrir a operação, prepare um helper específico a partir de uma receita conhecida; a limitação do runner não é uma limitação da API.

   Em importação/restauração/publicação Builder com subfluxos, usar `builder-subflow-integrity.md` antes da escrita. A checagem básica do pai não substitui o bloqueio de pacote `check_flow.py --for-import` nem a verificação das dependências remotas.
6. Verifique o efeito apropriado: leitura independente de documento/runtime/histórico, comportamento da jornada ou completude/consistência do relatório. Em timeout de escrita, reconcilie antes de reenviar.
7. Entregue o resultado solicitado e os artefatos, com cobertura e limitações concretas. Registre nova evidência para o próximo pedido não repetir a descoberta. Não terminar só com um plano quando a execução autorizada ainda puder avançar.

## Escolha de transporte

| Situação | Preferência e motivo |
|---|---|
| Analisar arquivo já disponível, gerar JSON, comparar versões | Scripts locais: evita rede, dados desnecessários e custo de contexto. Não reler conta sem precisar de estado mais atual. |
| Comando conhecido, key do bot disponível e operação comprovada | HTTP: reduz etapas de sessão e permite inspecionar envelope completo. |
| SDK disponível no projeto, método adequado e sender com controles equivalentes | SDK: reduz montagem repetitiva, oferece tipos e paginação. Ver `sdk.md`; usar por operação, não por preferência absoluta. |
| Extensão já carregada no Portal e operação autorizada naquele contexto | Proxy/PluginSender: aproveita sessão e contexto sem pedir outra credencial. Ver `blip-plugins`. |
| Operação administrativa exige usuário ou confirmação visual de canvas/resultado | Portal, ou API de usuário quando o mesmo recurso/principal estiver validado. |
| Investigar operação desconhecida | Documentação + observação controlada do Portal/rede; ensaiar efeitos em ambiente permitido. Não experimentar mutações em produção para descobrir uma URI. |

Primeiro escolha caminhos permitidos e capazes de confirmar o efeito. Entre eles, prefira o que já foi validado, exige menos requisições/dados e reutiliza sessão/artefatos existentes. Não existe medição que torne SDK sempre mais rápido ou HTTP sempre mais econômico. A opção alternativa é contingência documentada, não execução duplicada.

## Falhas e continuidade

- 401/403 ou LIME 66: verificar identidade, contrato, escopo e permissão; não mudar para credencial mais privilegiada por tentativa. A alternativa precisa de autorização própria.
- 67: distinguir ausência do recurso, host diferente, histórico não inicializado e bot errado. Não transformar todo 67 em lista vazia.
- Timeout/rede: distinguir leitura repetível de escrita de resultado incerto; fazer readback antes de retry de escrita. Uma exceção numa operação em lote não desfaz itens concluídos.
- Falta de método no SDK: usar envelope conhecido via sender/HTTP ou Portal; não inventar um método equivalente.
- Falta de receita: executar a investigação necessária no escopo disponível, guardar descoberta e preparar a implementação. Informar exatamente o acesso/decisão que impede concluir se ainda faltar algo.

## Limites dos recursos prontos

Perfis em `agents/` são instruções assumidas pelo mesmo agente; não exigem abrir outra instância, instalar CLI de terceiros ou iniciar subagentes.
