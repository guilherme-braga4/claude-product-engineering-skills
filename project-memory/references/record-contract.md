# Contrato da memória do projeto

Este é o único lugar que define o formato. `orchestrator` e `staff` apontam para cá; não copie o formato em outra skill. Quem aplica as regras é `scripts/memory.py`, e os testes em `tests/` as cobrem.

## Repositório da memória

Um repositório Git por projeto, fora dos repositórios de produto e fora do repositório de skills, sempre na branch principal, sem branches nem PR para registros. Clone-o fora de pastas sincronizadas pelo iCloud (`Documents`, `Desktop`), que despejam arquivos e fazem o git falhar.

```text
memoria.json                    {"projeto": "<nome>"}
registro/<time>/_time.json      o time existe quando este arquivo existe: id, escopo, criado_em
registro/<time>/<id>.md         um arquivo por registro; nunca editado depois de gravado
estado/<time>.md                onde o time está agora; regravado inteiro pelo próprio time
local/                          fora do Git: trava do script e a sessão do staff nesta máquina
```

A memória não é o repositório do staff. O do staff controla o projeto: PRDs oficiais, Roadmap, reportes e decisões. A memória guarda o que cada time sabe e onde está. O staff lê a memória como qualquer sessão e grava nela como o time `staff`; os ids de time são os mesmos nos dois repositórios.

## O que fica em cada máquina

Em `~/.claude/project-memory/` (ou em `PROJECT_MEMORY_HOME`):

- `config.json`: o nome desta máquina (`memory.py maquina <nome>`; por padrão, o hostname) e o caminho do clone de cada projeto.
- `sessoes/<id da sessão>.json`: o vínculo de cada sessão, `{"projeto", "time"}`.

O vínculo do repositório é `.project-memory.json` na raiz de um repositório de produto, com o mesmo conteúdo. O script usa o vínculo da sessão e, na falta dele, o do repositório, procurando da pasta atual para cima. O id da sessão vem de `CLAUDE_CODE_SESSION_ID`.

## Times

- O id usa minúsculas, dígitos e hífen. `guilherme` é reservado: é o usuário, destino de pergunta, não um time.
- O staff, quando o projeto tem um, é o time `staff`: ele se vincula como os demais, para poder perguntar e responder.
- Todo time tem uma linha de escopo dizendo o que é e o que não é dele.
- Criar um time é ato do usuário. O script recusa gravar ou vincular em time que não existe.

## Registro

Nome do arquivo e id: `<AAAA-MM-DD-HHMM>-<máquina>-<tipo>-<título em slug>`, com sufixo `-2`, `-3` em caso de repetição. A máquina no nome garante que duas máquinas nunca criem o mesmo arquivo.

Cabeçalho: uma linha por campo, `campo: <valor em JSON>`, entre duas linhas `---`. Depois, o corpo em Markdown.

| Campo | Regra |
|---|---|
| `id`, `time`, `data`, `maquina`, `sessao` | Escritos pelo script. Ninguém os informa. |
| `tipo` | `decisao`, `constatacao`, `suposicao`, `pergunta` ou `resposta`. |
| `titulo`, corpo | Obrigatórios em todo registro. |
| `decidido_por` | Obrigatório em `decisao`. |
| `evidencia` | Obrigatório em `constatacao`; opcional nos demais. |
| `para` | Obrigatório e exclusivo de `pergunta`: outro time do projeto ou `guilherme`. |
| `responde` | Obrigatório e exclusivo de `resposta`: o id de uma pergunta existente, de qualquer time. |
| `sobre` | Opcional: outro time do projeto de quem o registro fala. |
| `substitui` | Opcional: o id de um registro do próprio time que deixa de valer. |
| `sustenta` | Opcional: lista de requisitos, como `["app-b2c:RF01"]`. |
| `ocorrido_em` | Opcional: data ISO de quando aconteceu, se diferente da gravação (varredura). |

Campo que não está nesta tabela, ou que não vale para o tipo, é recusado. Um erro em qualquer registro de um lote impede a gravação do lote inteiro.

Derivado na leitura, nunca gravado:

- **Pergunta aberta:** `pergunta` sem `resposta` que a aponte e que não foi substituída.
- **Registro substituído:** o que é apontado pelo `substitui` de outro.

## Estado

`estado/<time>.md` tem cabeçalho escrito pelo script (`time`, `atualizado_em`, `maquina`, `sessao`) e corpo com as seções obrigatórias `## Foco`, `## Próximo passo` e `## Em andamento`, no modelo de [../assets/ESTADO-TEMPLATE.md](../assets/ESTADO-TEMPLATE.md). É o único arquivo regravado. Se duas máquinas do mesmo time o regravam quase ao mesmo tempo, vale a última gravação, e o cabeçalho mostra de qual máquina ela veio.

## Atualização e publicação

- **Ler** atualiza a cópia antes de mostrar. Sem acesso ao remote, a leitura avisa `NÃO atualizada`, com o motivo e a data da última atualização.
- **Gravar** atualiza, valida, escreve, commita só os arquivos da gravação e envia. Se outra máquina publicou no intervalo, o script atualiza de novo e reenvia, até três vezes.
- **Situação** de cada gravação: `publicado`; ou `gravado nesta máquina, NÃO publicado`, com o motivo; ou gravado sem remote. O que não foi publicado segue junto na próxima gravação.
- Cada commit do script tem a mensagem `memoria(<time>): <resumo>` e toca um time só.
- Várias sessões da mesma máquina dividem o mesmo clone; o script faz uma operação por vez.

## Conferência

`memory.py check` aponta, e sai com erro quando encontra:

- registro cujo cabeçalho diz um time diferente da pasta, ou cujo id não bate com o arquivo;
- registro ou estado de time que não existe, registro ilegível ou sem campo obrigatório;
- commit que tocou a memória de mais de um time, que não veio do script ou que veio de um time e tocou a de outro;
- registro alterado ou apagado depois de gravado.

Toda leitura roda a mesma conferência e avisa quando há problemas. O script não impede que alguém edite os arquivos à mão; ele torna o desvio visível.

## Vigia

`memory.py vigiar` roda até ser interrompido: a cada `--intervalo` segundos (90 por padrão) faz `git fetch` e, se o remote avançou, escreve uma linha por novidade. Não altera a cópia local nem grava nada; a leitura continua sendo feita por `ler`.

| Linha | Quando |
|---|---|
| `MEMÓRIA: <tipo> de <time> (<motivo>) · <título> · <id>` | Registro novo de outro time. Motivos: `para <time>`, `sobre <time>`, `responde a uma pergunta de <time>`. |
| `MEMÓRIA: estado de <time> atualizado` | Só com `--tudo`. |
| `MEMÓRIA: sem acesso ao remote; …` | Uma vez, depois de cinco consultas seguidas sem sucesso. |

Sem `--tudo`, só entra o que tem o time da sessão como destino. Com `--tudo` (o staff), entra todo registro e todo estado de outro time. O que o próprio time grava nunca vira aviso para ele.

## Aviso ao staff

A linha é `MEMÓRIA <time>: atualizada`, enviada pela sessão do time depois de publicar, só quando `memory.py staff` devolve um staff nesta máquina. O staff registra a própria sessão com `memory.py staff --marcar` (o id vem de `CLAUDE_CODE_HOST_SESSION_ID`, ou de `--id`) e a retira com `--limpar`. Esse registro fica em `local/`, por máquina.
