# Comando das orquestradoras

Conferido em 2026-12-03 no app desktop. As ferramentas e os parâmetros de sessão são os de [../../orchestrator/references/dispatch.md](../../orchestrator/references/dispatch.md); aqui fica só o que muda quando quem abre é o staff.

## Cadeia e tetos

`Staff → Orquestradora → Executor` é a única cadeia de três níveis permitida. O staff não escreve entregável e não conta como worker.

| Teto | Valor padrão (`projeto.json`, `tetos`) |
|---|---|
| Orquestradoras ativas | 4 |
| Executores ativos no projeto inteiro | 8 |
| Por orquestradora | 4 executores e 2 escritores, como já manda a `orchestrator` |

Divida o teto de executores entre as orquestradoras ativas e escreva a cota de cada uma no brief. Diante de rate limit, lentidão ou erro repetido, não abra outra orquestradora: reduza as cotas, salve o estado e avise o usuário.

## Abrir uma orquestradora

`mcp__ccd_session__start_session` com `initiation: "user_asked"` (ativar `/staff` é o pedido do usuário para que cada frente rode em sessão própria), `context: "fresh"`, `cwd` no repositório do time quando ele não for esta pasta, `title` `<projeto> · <time>` e `name` com o id do time. Não passe `model`: a orquestradora planeja e herda o modelo mais capaz. Anote o id em `local/sessoes.json`.

A `orchestrator` é reservada à ativação pelo usuário (`disable-model-invocation: true`): uma sessão aberta por você não consegue carregá-la, e o app instrui a não reproduzir o fluxo dela por outro caminho (conferido em 2026-12-03). Enquanto for assim, abra a sessão com o brief abaixo e peça ao usuário que digite `/orchestrator` nela; diga a ele qual sessão espera. Se o usuário liberar a invocação pelo modelo nessa skill, a primeira linha do brief passa a mandar carregá-la e esse passo some. Não contorne a reserva mandando a sessão ler o `SKILL.md`.

```text
Você é a orquestradora do time <time> do projeto <projeto>, sob um staff. O modo de
orquestração é ativado pelo usuário com /orchestrator; siga a seção "Quando há staff"
e o contrato em <caminho absoluto>/staff/references/report-contract.md.

Repositório do staff: <caminho absoluto>
Memória do projeto: <projeto>, time <time> (vincule-se com a skill project-memory) | <não há>
Seu reporte: <caminho absoluto>/times/<time>.json (só você escreve este arquivo)
PRD oficial: <caminho>, versão <v>, sha256 <hash>
Etapa liberada do Roadmap: <nenhuma — modo de previsão | id e nome da etapa>
Cota de executores: <n> ativos, <m> escritores
Pedido deste turno: <previsão completa | abrir a wave da etapa liberada | atualizar o reporte>
```

**Modo de previsão** (antes de o usuário aprovar o Roadmap): a orquestradora lê, quebra a frente em etapas e tarefas até produção, escreve o reporte e encerra o turno. Não abre executores.

## Executores sob uma orquestradora aberta pelo staff

## Adotar orquestradoras que já existem

Quando o usuário aponta orquestradoras que já rodavam antes de você, nesta máquina ou em outra, você não as abre nem manda brief: grava a adoção na memória do projeto e o usuário a confirma em cada sessão. É a palavra dele que põe a sessão sob o staff; um registro seu, sozinho, não. Sem memória do projeto, o usuário cola na sessão o brief de "Abrir uma orquestradora".

1. **Vincule-se ao time `staff`** com a skill `project-memory`. Se o time não existe, criá-lo é ato do usuário.
2. **Grave uma `decisao`** com `--decidido-por guilherme`, depois de o usuário confirmar o texto: "O projeto <projeto> passa a ter staff; os times reportam a ele". No corpo: o que muda para o time (seção 10 da `orchestrator`), o remote do repositório do staff, os caminhos relativos do reporte (`times/<time>.json`) e dos PRDs oficiais, o recorte aberto e a etapa liberada, se houver. Nada de caminho absoluto: ele não vale na outra máquina.
3. **Grave uma `pergunta` para cada time adotado** (`--para <time>`): se leu a decisão `<id>`, onde está, o que está em execução e que acordos tem em aberto com outros times.
4. **Entregue ao usuário a linha** que ele diz em cada orquestradora: "O <projeto> agora tem staff. Leia a memória do time `staff` e siga a adoção da seção 10 da `orchestrator`."
5. **Pergunta aberta é time ainda não adotado.** `memory.py ler staff` lista as que faltam. Não cobre, não libere etapa e não conte como sob o seu comando o time que não respondeu; diga ao usuário quais faltam e em qual máquina estão.
6. **Com a `resposta`**, anote a sessão do time, se for desta máquina, e confira se o reporte dele chegou (`staff.py ingest`). Time de outra máquina só entrega reporte se tiver o clone do repositório do staff; enquanto não tiver, o que você sabe dele é o que está na memória, e o Roadmap não conta o avanço dele. Diga isso no reporte.

Conferido em 2026-12-03: uma sessão aberta por outra consegue abrir uma terceira, mas o app pede a aprovação do usuário nessa sessão quando o modo de permissão dela não cobre a chamada. O app também recusa abrir sessões em um turno iniciado por mensagem de outra sessão (ainda não conferido para a cadeia de três níveis). Por isso:

1. A orquestradora tenta abrir executores como sessões, como no `dispatch.md`.
2. Se o app pedir aprovação, ela espera; avise o usuário em qual sessão a aprovação está pendente. Nenhuma sessão aprova o pedido de outra.
3. Se o app recusar, ela usa o caminho "Sem sessões" do `dispatch.md` (um subagente por tarefa, mesmo brief e mesmo contrato) e diz isso no reporte.

## Cobrar, repassar e encerrar

- **Mensagem é gatilho, não dado.** `SendMessage` com `to` igual ao id `local_…`: "atualize o seu reporte", "decisão D-012 registrada em `decisoes/D-012.md`", "etapa <id> liberada". O conteúdo fica nos arquivos.
- **A nota de retorno traz 400 caracteres.** Peça que a primeira linha seja `REPORTE <time>: atualizado | PERGUNTA <time>: … | BLOQUEADO <time>: …` e leia o resto em `times/<time>.json`.
- **Sessão que não responde ou não existe mais:** abra outra com o mesmo brief; o estado dela está no repositório do time e no reporte, não na sessão.
- **Parar:** `stop_session` quando a premissa da frente caiu (PRD mudou, etapa suspensa). Arquivar só com o sim do usuário.
- **Outro computador:** o time escreve o próprio `times/<time>.json` e envia pelo remote do repositório do staff; você não manda mensagem a sessões de outra máquina.

## Com memória do projeto

A memória ([../../project-memory/references/record-contract.md](../../project-memory/references/record-contract.md)) é onde você lê; a sessão é como você cobra. Leia ao receber um aviso de um time, ao mudar de ciclo, antes de um reporte e antes de afirmar algo sobre um time; não fique relendo fora desses momentos.

| Situação | O que fazer |
|---|---|
| A memória responde e o estado do time é recente | Use e siga, sem acionar a sessão |
| Falta algo e o time tem sessão viva nesta máquina (`local/sessoes.json`) | Mande a mensagem de gatilho; o time grava na memória e você lê de lá |
| Falta algo e o time só existe em outra máquina | Grave uma `pergunta` para o time e diga ao usuário que ela espera um turno daquela sessão |

- **Leitura direta de uma sessão local é permitida** (`list_events`), mas o que você aprender assim e for usar, peça ao time para registrar; senão a outra máquina não vê.
- **Avisos que você recebe.** `MEMÓRIA <time>: atualizada` vem de qualquer orquestradora desta máquina, aberta por você ou pelo usuário, depois que ela publicou. `REPORTE <time>: atualizado` continua valendo para `times/<time>.json`. Para os dois a reação é a mesma: `memory.py ler <time>` e, se for o caso, `staff.py ingest`. Um aviso que chega com você ocupado espera o fim do seu turno.
- **Idade sempre dita.** Ao informar algo de um time, diga de quando é o estado e de qual máquina veio. Se a leitura avisar `NÃO atualizada`, repita o aviso. Não apresente dado antigo como atual.
- **Antes de um reporte**, peça "atualize a memória" às sessões locais e espere; dos times de outra máquina, mostre a idade do estado e o que ficou sem confirmação.
- **Você também é um time na memória** (`staff`): grava perguntas, respostas e decisões que o usuário tomou e que valem para mais de um time. Trade-off continua em `decisoes/<id>.md`.
- **Limites do app.** Depois de muitas retomadas automáticas seguidas, os avisos passam a esperar o próximo turno do usuário; a memória já estará publicada. E em um turno iniciado por um aviso você não consegue abrir sessões: leia, anote o que ficou liberado e abra no seu próximo turno.
- **Times de outra máquina não mandam aviso; quem avisa é o vigia.** Enquanto acompanha o projeto, mantenha ligado `memory.py vigiar --tudo` pela ferramenta `Monitor`, como manda a seção 6 da `project-memory`. Cada linha `MEMÓRIA: …` traz o time e o id; leia só o que ela aponta.
