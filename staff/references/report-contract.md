# Contrato de reporte entre o staff e os times

Este é o único lugar que define o formato. A `orchestrator` aponta para cá; não copie o formato em outra skill.

## Repositório do staff

Um repositório por projeto, fora dos repositórios de produto e fora do repositório de skills:

```text
projeto.json               nome, gordura, tetos, PRDs oficiais e times
prds/<id>/PRD.md           versão oficial de cada PRD
times/<time>.json          reporte de cada time; só a orquestradora do time escreve o próprio arquivo
decisoes/<id>.md           um arquivo por trade-off, no formato da skill trade-off
relatorios/AAAA-MM-DD.md   reporte diário gerado
ROADMAP.md                 Roadmap do projeto gerado; ninguém edita à mão
staff.db                   SQLite: histórico diário, degraus registrados e decisões; só o staff escreve
local/                     fora do Git: ids de sessão, que são locais e efêmeros
```

Quando o projeto tem memória, ela mora neste mesmo repositório (`memoria.json`, `registro/<time>/`, `estado/<time>.md`), com os mesmos ids de time; o formato dela é definido só em [../../project-memory/references/record-contract.md](../../project-memory/references/record-contract.md). O reporte diz quanto falta e quando; a memória diz o que o time sabe, decidiu e onde está.

O arquivo é o canal de dados. Mensagem entre sessões serve só de gatilho ("atualize o seu reporte"), porque a nota de uma sessão carrega 400 caracteres e a sessão pode não existir amanhã. O Guilherme também é um time: `times/guilherme.json`, mantido pelo staff, guarda as etapas que são dele (system design, aprovações), para que entrem no prazo como as demais.

## `projeto.json`

```json
{
  "projeto": "vcharge",
  "gordura": 0.30,
  "tetos": {"orquestradoras": 4, "executores": 8},
  "prds": [{"id": "app-b2c", "versao": "0.20", "sha256": "…", "arquivo": "prds/app-b2c/PRD.md", "claro": false}],
  "times": [{"id": "api", "repo": "/caminho/absoluto/do/repo",
             "copias_prd": [{"prd": "app-b2c", "ref": "main", "caminho": "docs/fontes-produto/PRD.md"}]}]
}
```

`prds` é escrito por `staff.py prd-add`. `claro` só vira `true` depois do gate de clareza do staff e volta a `false` a cada versão nova. `copias_prd` lista onde cada time guarda a sua cópia, para `staff.py prd-check` comparar com a oficial; `ref` vazio lê o working tree.

## `times/<time>.json`

Modelo em [../assets/TEAM-REPORT-TEMPLATE.json](../assets/TEAM-REPORT-TEMPLATE.json).

| Campo | Regra |
|---|---|
| `time`, `atualizado_em` | Obrigatórios. Data ISO. |
| `prds` | `{"<prd>": "<sha256 da cópia que o time usa>"}`. Diferente do oficial gera aviso. |
| `paralelismo` | Quantas tarefas o time toca ao mesmo tempo. Padrão 1. |
| `producao_via` | Só quando a última etapa do time não é produção: o id do time que leva a entrega até lá. |
| `etapas[]` | `id`, `nome`, `ordem`, `dono` (`time` ou `guilherme`), `criterio_saida` observável, `evidencia` (vazia até fechar), `marco` opcional (`homologacao` ou `producao`). |
| `tarefas[]` | `id`, `etapa`, `titulo`, `sustenta`, `estado`, `estimativa_dias`, `depende_de`, e ao concluir `concluida_em` e `evidencia`. `jira` quando o card existir. |
| `bloqueios[]` | `descricao`, `aguarda` (`guilherme` ou `time:<id>`), `desde`. |

Regras que `staff.py ingest` recusa como erro:

- **A previsão cobre o projeto inteiro.** Todas as etapas e todas as tarefas previstas até produção, desde o primeiro reporte, mesmo antes de qualquer execução.
- **A última etapa é produção.** `marco: "producao"` na etapa de maior `ordem`, ou `producao_via` apontando o time que publica.
- **Estimativa sempre em faixa.** `estimativa_dias: [mín, máx]` com `mín < máx`, em dias corridos de trabalho de IA no modelo de execução, já contando a espera previsível por outro time. Estimativa cravada é recusada.
- **Rastreio ao PRD.** `sustenta` usa `<prd>:<ID>` (`app-b2c:RF07`) e só ids que existem no PRD oficial. Tarefa sem requisito (infraestrutura, por exemplo) usa lista vazia.
- **Dependência explícita.** `depende_de` usa `<time>:<id da tarefa>` e vale também entre times.
- **Concluída tem prova.** `concluida_em` e `evidencia` (commit, PR, card) preenchidos.

Estados da tarefa: `prevista`, `em_execucao`, `concluida`, `bloqueada`, `descartada`. Tarefa descartada sai de todos os denominadores; não apague a linha.

## Previsão não é TaskPlan

A previsão é uma lista leve: sem aceite binário, sem arquivos esperados, sem card no Jira. O TaskPlan detalhado e os cards continuam nascendo só quando a wave abre, como manda `valeti-jira-delivery`. Quando o TaskPlan de uma wave muda o que estava previsto (tarefa nova, descartada, estimativa revista), a orquestradora atualiza o reporte no mesmo turno.

## Quando a orquestradora atualiza

1. Antes da primeira wave: a previsão completa.
2. Ao fim de cada wave e sempre que uma tarefa muda de estado.
3. Quando o plano da frente muda. Mudança que altera etapas é pedida ao staff antes; o Roadmap é dele.
4. Quando o staff pedir.
