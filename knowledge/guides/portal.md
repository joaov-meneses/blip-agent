# Mapa do Portal observado

| Área | Caminho observado | O que foi identificado |
|---|---|---|
| Criar fluxo | `/application/create/marketplace` → `/application/create/name/` | Escolher template ou construir do zero, informar nome e criar |
| Builder/Studio | `/application/detail/{id}/templates/builder` | Canvas, blocos, salvamento, configuração, publicação, variáveis |
| Conexão | menu Informações de conexão | Builder/SDK/HTTP e endpoints de messages/notifications/commands |
| Chaves | menu Chaves de acesso | Chave padrão existente; nenhuma chave criada/rotacionada |
| Histórico Builder | Configuração > Versões > Versões Publicadas | Publicação do laboratório confirmada e JSON baixado |
| Simulador | Ícone de teste > Testar chatbot publicado | Iframe carregou o laboratório online; envio bloqueado pela ferramenta de interação |
| Analytics PRD | link legado `/dashboard/general` | Redirecionou para `/analytics/dashboard` |

Links de serviços abriram nova aba. A primeira aba criada automaticamente apresentou renderização incompleta; navegar pelo href observado na aba original funcionou. Após navegação, aguardar um elemento da nova tela; snapshots imediatos podem mostrar conteúdo anterior ou estado transitório (`NaN` no zoom).

Rotas com `{id}` são padrões derivados de links vistos, não autorização para enumerar bots desconhecidos. Usar o inventário de serviços e links atuais. Para uma nova página, registrar sua condição real: vista, operação testada, bloqueada ou pendente; não confundir presença de menu com teste da funcionalidade.
