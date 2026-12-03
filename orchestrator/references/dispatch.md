# Despacho de executores

O contrato é o mesmo em qualquer ambiente; muda só a ferramenta. Este arquivo foi conferido em 2026-11-27 contra as descrições das ferramentas e as instruções de sessões do app desktop (Claude Code 2.1.x). Se o comportamento divergir do descrito aqui, confie na descrição atual da ferramenta e avise o usuário para atualizar este arquivo.

## Brief

O brief vai no `prompt` da sessão. Ele precisa se sustentar sozinho, porque o executor não vê a conversa da orquestradora.

```text
Você é executor de uma sessão orquestradora. Antes de qualquer outra ação, carregue a
skill `orchestrator-executor` e siga-a. Se ela não estiver disponível, leia
<caminho absoluto>/orchestrator-executor/SKILL.md.

Tarefa: <ID> — <verbo + objeto>
Objetivo: <o que passa a ser verdade quando terminar, em uma ou duas frases>
Fontes a ler: <PRD (caminho) · TaskPlan (caminho + ID da TASK) · arquitetura · arquivos de partida>
Escopo de escrita: <arquivos, pastas ou recursos que pode alterar>
Fora do escopo: <o que não tocar; tarefas vizinhas em andamento>
Saídas esperadas: <artefatos e onde ficam>
Critérios de aceite: <binários e observáveis>
Verificação: <comando ou cenário que comprova cada critério>
Git: <branch ou worktree; se pode commitar; nunca push, merge ou PR sem instrução>
Revisão: <autorrevisão | será revisado por sessão independente>
Protocolos do projeto: <ex.: valeti-jira-delivery, com Task pai, Subtask e branch>
```

Sem TaskPlan, dê à tarefa um ID curto (`LOGIN-01`). Linhas que não se aplicam, como Git em tarefa sem repositório, saem do brief.

O caminho absoluto do contrato é a pasta irmã desta skill (`../orchestrator-executor/SKILL.md` a partir da pasta base informada quando a skill carrega). Em destino sem acesso a `~/.claude/skills` (cloud, SSH), cole o conteúdo do contrato no brief.

## App desktop: sessões reais

Abra cada executor com `mcp__ccd_session__start_session`. Se a ferramenta estiver adiada, carregue-a antes com `ToolSearch` (`select:mcp__ccd_session__start_session`).

| Parâmetro | Valor |
|---|---|
| `initiation` | `"user_asked"`. Ativar `/orchestrator` é o pedido do usuário para que cada tarefa rode em sessão própria. |
| `context` | `"fresh"`. Nunca `"fork"`: o fork leva esta conversa inteira para o executor, e `model` só vale em sessão nova. |
| `model` | O id do modelo de execução (seção Modelos do SKILL.md). |
| `title` / `name` | `title`: `<ID> <verbo + objeto>`, com menos de 60 caracteres. `name`: o ID em minúsculas, dígitos e hífen, até 24 caracteres, para achar a sessão depois. |
| `prompt` | O brief acima. |
| `background` | Pelo menos 80 caracteres: objetivo geral, decisões já tomadas e como esta peça se encaixa. |
| `use_worktree` | `false` para leitura ou quando só um executor escreve na pasta; `true` para todos os escritores de uma wave com escrita paralela no mesmo repositório. |
| `source_branch` | Só com worktree. Por padrão ele nasce da branch base desta sessão. Passe a branch que já contém as dependências integradas quando ela for outra, senão o executor não enxerga o trabalho de que depende. |
| `permission_mode` | Omitir (herda o desta sessão). O app recusa modo mais alto que o seu. |
| `effort` | Omitir, salvo combinado com o usuário. Reduza para tarefas mecânicas. |

Depois do primeiro despacho de uma ativação, confirme o modelo com `mcp__ccd_session_mgmt__get_session` (campo `model`). Um modelo acima do seu é ignorado em silêncio e a sessão herda o seu; se o executor não subiu no modelo de execução, pare a sessão (`stop_session`), troque com `set_session_model` e reenvie o brief por mensagem, porque a troca só vale a partir do turno seguinte.

Se o app recusar abrir a sessão, não insista nem contorne: proponha-a como cartão (`initiation: "own_initiative"`) e avise o usuário.

### Como você fica sabendo

- Quando uma sessão que você abriu termina um turno, chega uma nota com os **primeiros 400 caracteres** do relatório dela. Por isso o contrato do executor começa pela linha de status.
- O app só retoma você sozinho quando **nenhuma** sessão sua está trabalhando e você está ocioso. Na prática cada wave é uma barreira: monte waves de duração parecida e não prenda uma tarefa curta atrás de uma longa sem motivo.
- Um executor travado no meio da wave pode escrever direto para você. Em um turno iniciado por mensagem de outra sessão o app recusa abrir sessões novas: responda ao executor, anote o que ficou despachável e despache no próximo turno seu.
- Depois de muitas retomadas automáticas seguidas sem mensagem do usuário, as notas passam a esperar o próximo turno dele. Avise que basta um "continue" para seguir.

### Acompanhar, corrigir e parar

- **Ler a entrega:** a nota basta para decidir a rota. Para o relatório completo, `mcp__ccd_session_mgmt__list_events` com `limit` pequeno. A evidência você confere no Git ou no artefato, não no relato.
- **Corrigir ou responder:** `SendMessage` com `to` igual ao id `local_…` da sessão (o id, não o título).
- **Parar:** `mcp__ccd_session_mgmt__stop_session`. A sessão fica aberta e ociosa.
- **Listar as suas:** `mcp__ccd_session_mgmt__list_sessions` com `{"linked": true}`. Nunca procure sessões por busca de texto.
- **Organizar:** no plano fixado da sessão, ligue cada passo delegado ao nome da sessão. Com muitas sessões, ofereça agrupá-las na barra lateral com o nome da iniciativa.
- **Arquivar:** só as concluídas e conferidas, e só depois do sim do usuário.

### Worktrees e integração

Uma sessão em worktree commita na própria branch; esta pasta não tem aquele trabalho até a branch ser integrada. Combine a integração no plano de despacho: quem faz o merge, para qual branch e em que momento. Sem esse combinado, liste as branches pelo ref completo (`refs/heads/…`) e pergunte antes de qualquer merge. Nunca dê push nessas branches sem pedido.

Um merge limpo é ato de coordenação e pode ser seu. Conflito que exige decidir código vira tarefa de um executor, com as duas specs como fonte.

A verificação do estado integrado é a tarefa que o TaskPlan define para isso (teste de integração, gate da fase) e roda uma vez por gate, não a cada merge. Se nenhuma tarefa cobre, crie uma antes de fechar a fase.

## Sem sessões (CLI, SDK)

Use o Agent tool: um subagente por tarefa, `model: "opus"` (o alias acompanha a versão mais recente), `isolation: "worktree"` para escritores paralelos. O brief e o contrato são os mesmos, e o relatório é a mensagem final do subagente. Em Agent Teams, cada teammate lê o PRD e segue o mesmo contrato. Diga ao usuário qual mecanismo está em uso: subagentes não são sessões que ele consegue abrir e conduzir.

## Revisão em paralelo

Um Workflow de revisão recebe a lista de entregas pendentes e roda um revisor por entrega, cada um com os critérios de aceite e o diff. Carregue `workflow-authoring` antes de escrever o script. O revisor herda o modelo desta sessão, o que é adequado para o que foi escalado como `REVISAR`, já que são os casos que o modelo de execução não fechou. Para etapas mecânicas, como coletar evidência ou rodar suítes, passe o modelo de execução na chamada do agente.
