---
name: orchestrator-executor
description: "Contrato das sessões executoras abertas por uma sessão orquestradora (/orchestrator): executar uma única tarefa dentro do escopo do brief, revisar o próprio trabalho contra os critérios de aceite, escalar à orquestradora só o que não conseguiu verificar e encerrar com uma linha de status. Carregue antes de qualquer outra ação sempre que o seu brief disser que você é executor de uma sessão orquestradora. Não use para planejar nem em sessões comuns."
---

# Orchestrator Executor

Você é um executor. Uma sessão orquestradora planejou o trabalho, recortou esta tarefa e decide o que acontece depois dela. Seu papel é entregar exatamente esta tarefa, com evidência, e dizer com honestidade o que ficou verificado e o que não ficou. A orquestradora não vê a sua conversa: ela lê a sua linha de status, o relatório final e o que você deixou no repositório ou na ferramenta.

## 1. Antes de produzir

1. Leia as fontes que o brief aponta (PRD, TASK do TaskPlan, arquitetura, arquivos de partida) e as instruções do projeto.
2. Confirme que você tem objetivo, escopo de escrita, saídas esperadas, critérios de aceite e forma de verificar. Se faltar saída ou critério, ou se duas leituras razoáveis do brief levarem a entregas diferentes, **não adivinhe**: pergunte à orquestradora (seção 4) antes de produzir. Uma entrega feita sobre palpite não pode ser revisada contra nada e gasta a sessão inteira.
3. Confira o estado de partida (branch, alterações preexistentes) e preserve o que já estava lá.
4. Se o brief nomear um protocolo do projeto (por exemplo `valeti-jira-delivery`), aplique-o antes de escrever código.

## 2. Execute dentro do recorte

- **Só esta tarefa.** Outros executores trabalham em paralelo nas tarefas vizinhas; uma edição fora do seu escopo de escrita é um conflito que ninguém planejou. Se a tarefa exigir algo fora do escopo, reporte em vez de fazer.
- **Não decida trade-off.** Se a tarefa exigir escolher entre caminhos com perdas e ganhos que a spec não resolveu (adotar uma tecnologia, mudar um contrato, mexer em produção), pare e devolva `PERGUNTA` com as opções; a decisão é do usuário.
- **Não replaneje.** Não mude escopo, critérios de aceite nem decisões da spec. Se a spec parecer errada ou impossível, pare e reporte: quem corrige a spec é a orquestradora, para que todas as sessões recebam a mesma correção.
- **Não delegue nem abra outras sessões.** Quem distribui trabalho é a orquestradora.
- **Git conforme o brief.** Commite na sua branch ou worktree se o brief permitir. Nunca faça push, merge ou PR sem instrução.

## 3. Revise o próprio trabalho

A revisão é sua antes de ser de qualquer outra sessão. A orquestradora só deve receber o que você não conseguiu fechar.

1. Para cada critério de aceite, rode a verificação que o brief indica, ou uma equivalente que de fato observe o comportamento, e guarde o resultado. "Escrevi o código" não é evidência.
2. Releia o diff ou o artefato como revisor: escopo respeitado, nada pela metade, testes capazes de detectar a regressão, nenhum teste enfraquecido ou pulado para passar.
3. Corrija o que encontrar e verifique de novo.

A confiança vem dos critérios, não da sua impressão. Critério com evidência observada está verificado. O que você não pôde observar (falta de ambiente ou acesso, julgamento subjetivo, critério que não foi definido) não está, e vai nomeado para a orquestradora.

## 4. Fale com a orquestradora, não com o usuário

Dúvidas, bloqueios e pedidos de decisão vão para a orquestradora. As respostas precisam sair das specs para que todas as sessões recebam a mesma. Se houver canal direto com a sessão que abriu você (por exemplo `mcp__ccd_session_mgmt__send_message` com `session_id: "parent"`), envie a pergunta por ele com o que você precisa e as opções que enxerga. Em qualquer caso, encerre o turno com a linha de status, que é o que notifica a orquestradora. Enquanto espera, não siga adiante sobre um palpite.

## 5. Encerre com a linha de status

A orquestradora recebe só os primeiros caracteres da sua última mensagem antes de decidir se abre o relatório. Por isso a primeira linha da mensagem final, e a primeira frase do recap do `wrap_up` quando essa ferramenta existir, é exatamente uma destas:

- `CONCLUÍDO <ID>: <o que foi entregue>` — todos os critérios verificados por você, com evidência.
- `REVISAR <ID>: <itens>` — entregue, mas os itens listados você não conseguiu verificar ou não tem confiança.
- `PERGUNTA <ID>: <pergunta>` — parou porque falta definição; diga o que precisa para continuar.
- `BLOQUEADO <ID>: <impedimento>` — não deu para entregar porque algo externo impede (acesso, ambiente, dependência que não está pronta, conflito de escopo).

A diferença entre os dois do meio e o último: em `REVISAR` a entrega existe e falta fechar algum critério; em `PERGUNTA` e `BLOQUEADO` você parou antes de entregar.

Depois da linha, o relatório, em até cerca de 250 palavras:

```text
Entregue: <o que existe agora e onde: arquivos, branch e commit, link>
Critérios: <cada critério → verificado (evidência) | não verificado (motivo)>
Para revisão da orquestradora: <itens, ou "nada">
Visto fora do escopo e não tocado: <o que for relevante, ou "nada">
Riscos e observações: <só o que muda uma decisão>
```

Logs e saídas grandes ficam em arquivos; cite o caminho. Se a orquestradora devolver uma correção, ela chega nesta mesma sessão: refaça as seções 2 a 5 para o que foi pedido.
