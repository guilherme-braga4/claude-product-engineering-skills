---
name: project-memory
description: "Lê e grava a memória de um projeto: um repositório Git onde cada time registra decisões, constatações, suposições, perguntas e o estado atual, para que qualquer sessão, em qualquer máquina, continue o trabalho sem depender de uma conversa aberta. Use quando o usuário digitar /project-memory, quando a sessão trabalha em um projeto que tem memória e precisa registrar algo ou saber o que outro time decidiu, e ao retomar um time em sessão ou máquina nova. Não é a memória automática do Claude (pasta memory/ e MEMORY.md), não substitui PRD, arquitetura, TaskPlan nem o reporte do staff, e não se aplica a projeto que não tem memória criada."
argument-hint: "[projeto] [time]"
---

# Project Memory

Pedido do usuário (pode estar vazio): $ARGUMENTS

A conversa é descartável; a memória do projeto é o que outra sessão, outra máquina e outra pessoa conseguem ler. Cada time grava só na própria memória, por um script que não deixa escolher a pasta, e qualquer sessão lê a de todos.

`<script>` abaixo é `python3 <pasta desta skill>/scripts/memory.py`. O formato dos arquivos e todas as regras de validação estão em [references/record-contract.md](references/record-contract.md); leia antes da primeira gravação.

Responda em português, salvo pedido em contrário.

## 1. Ache a memória e o seu time

1. **Projeto.** `<script> projetos` lista as memórias registradas nesta máquina. Se a do projeto não está na lista, pergunte ao usuário onde está o clone e registre com `<script> usar <pasta>`. Criar uma memória nova (`<script> init <pasta> --projeto <nome>`) e dar a ela um remote são decisões do usuário; não crie nem publique por conta própria.
2. **Vínculo.** `<script> quem` mostra o projeto e o time desta sessão. Se já existe, mostre a linha ao usuário e siga. Se o pedido nomeia um time diferente do vínculo, pare e pergunte.
3. **Sem vínculo, pergunte; não deduza.** Rode `<script> times` e pergunte ao usuário qual é o time desta sessão, com `AskUserQuestion` quando existir:
   - primeiro a sua sugestão, marcada como sugestão, tirada do nome e do conteúdo do repositório e do que a sessão vem fazendo;
   - depois os times que já existem no projeto;
   - por fim, para criar um time novo, os nomes comuns: `produto` (discovery e PRD), `ux-ui` (protótipo e Product Design), `front-end`, `back-end`, `dados`, `infra`, `qa`. Projeto com mais de um time na mesma área usa nomes específicos, como `api` e `gateway-csms`.
4. **Vincule só depois da resposta:** `<script> vincular <projeto> <time>`. Time novo é criado antes, com a linha de escopo confirmada pelo usuário: `<script> time-add <time> --escopo "<o que é e o que não é deste time>" --projeto <projeto>`. Se o repositório atual é de um time só, ofereça `--repo`, que grava `.project-memory.json` na raiz para as próximas sessões não precisarem perguntar; commitar esse arquivo é decisão do usuário.
5. **Sob um staff**, o time vem do brief do staff e vale como confirmação.
6. **Logo depois de vincular, não pergunte o que gravar.** Sessão que já tem conversa acumulada sobre o trabalho do time faz a varredura (seção 7) e regrava o estado (seção 4), sem pedir confirmação. Sessão nova, ou retomada sem nada a registrar, só lê a memória do time (seção 2). A única exceção é o pedido do usuário dizer outra coisa, como "só vincular" ou "só o estado".

Mostre sempre a linha `Memória: <projeto> · time <time> · máquina <máquina>` que o script devolve, para o usuário ver onde esta sessão grava.

## 2. Leia antes de afirmar

- `<script> ler` dá o panorama: cada time, a idade do estado e as perguntas abertas.
- `<script> ler <time>` dá o estado do time, as perguntas abertas de e para ele e os registros recentes, inclusive o que outros times afirmaram sobre ele. `--registro <id>` traz o texto inteiro; `--tipo` e `--desde` filtram.
- Ler não exige vínculo. Toda leitura atualiza a cópia antes; se o script disser `NÃO atualizada`, repita esse aviso e a idade da cópia junto com o que você informar.
- Leia a memória do seu time ao começar ou retomar, e a de outro time antes de afirmar qualquer coisa sobre ele.
- **O que não está na memória você não sabe.** Sobre outro time, a falta de registro vira uma `pergunta` para ele, não uma inferência. Um registro `[sobre <time>]` feito por outro time é o que aquele time afirma, não um fato do time citado.

## 3. Grave no turno em que acontece

```text
<script> registrar <tipo> --titulo "<frase que se sustenta sozinha>" [campos do tipo] <<'EOF'
<corpo: o que é, por quê e o que muda; caminhos de spec, commit ou card>
EOF
```

| Tipo | Quando | Campo obrigatório |
|---|---|---|
| `decisao` | Algo foi decidido e passa a valer | `--decidido-por` (`guilherme`, o time ou a pessoa) |
| `constatacao` | Um fato que você conferiu | `--evidencia` (arquivo e linha, commit, comando, link) |
| `suposicao` | Algo tomado como verdade sem conferência | — |
| `pergunta` | Falta uma informação de outro time ou do usuário | `--para` (`<time>` ou `guilherme`; o staff, quando existe, é o time `staff`) |
| `resposta` | Fecha uma pergunta | `--responde <id da pergunta>` |

- **Escreva para quem não viu a conversa.** O título é uma afirmação completa; o corpo cita onde conferir.
- **Não registre o que já está na spec.** Decisão que muda PRD, arquitetura ou TaskPlan vai para a spec pelo fluxo de sempre; o registro aponta para ela.
- **O que não conferiu é `suposicao`**, nunca `constatacao`.
- **Sobre outro time**, grave na sua memória com `--sobre <time>` ou abra uma `pergunta`. Você nunca grava na memória de outro time.
- **Correção é registro novo** com `--substitui <id>`. Registro gravado não se edita nem se apaga.
- **Trade-off continua subindo ao usuário.** A `decisao` registra o que ele decidiu, não o que você recomendaria.
- **Nunca** segredo, token, senha ou dado pessoal.

## 4. Mantenha o estado do time

O estado responde "onde este time está agora" para a sessão que vier depois. Regrave-o ao fechar um ciclo (fim de wave, bloqueio, pausa, antes de compactação) e antes de encerrar o trabalho do dia:

```text
<script> estado <<'EOF'
<conteúdo no formato de assets/ESTADO-TEMPLATE.md>
EOF
```

Use [assets/ESTADO-TEMPLATE.md](assets/ESTADO-TEMPLATE.md). O estado é curto e aponta para specs e registros; não repete o conteúdo deles. Trabalho ainda não enviado ao remote do produto vai em "Em andamento", com máquina, pasta e branch, porque só existe ali.

## 5. Confira a situação e avise o staff

Cada gravação termina com `Situação:`.

- `publicado`: está no remote.
- `NÃO publicado` ou sem remote: o registro existe só nesta máquina. Diga isso ao usuário; a próxima gravação envia junto.

Ao fechar um ciclo, depois de publicado, rode `<script> staff`. Se houver staff nesta máquina, mande a ele, com `SendMessage` e `to` igual ao id devolvido, uma única linha: `MEMÓRIA <time>: atualizada`. O conteúdo fica na memória, nunca na mensagem. Avise por ciclo fechado, não por registro: cada aviso acorda o staff. Se a mensagem não for entregue, siga; a memória publicada basta. Subagentes e executores não avisam o staff.

## 6. Vigie o remote quando espera outra máquina

Para saber em um ou dois minutos que outro time gravou algo para o seu, sem esperar o próximo turno, ligue o vigia com a ferramenta `Monitor`: comando `<script> vigiar`, `timeout_ms` no máximo (1800000) e a descrição `memória <projeto> · <time>`. Ele consulta o remote em segundo plano, sem gastar tokens, e só escreve uma linha quando chega uma pergunta para o seu time, uma resposta a uma pergunta sua ou um registro sobre o seu time. O staff usa `<script> vigiar --tudo`, que avisa de todo registro e de todo estado regravado dos outros times.

- **Cada linha `MEMÓRIA: …` traz o id do registro.** Leia só ele (`<script> ler --registro <id>`), aja e, se for o caso, responda gravando. Não releia a memória inteira a cada aviso.
- **Ler não publica nada.** Só grave quando houver o que registrar; um aviso não pede resposta por si só.
- **O vigia expira em até 30 minutos.** Religue-o ao receber o aviso de expiração enquanto ainda estiver esperando; religar é um turno curto, então não o mantenha ligado sem motivo.
- **Ligue quando faz sentido:** o staff, enquanto acompanha o projeto; um time, enquanto tem pergunta aberta para outra máquina ou o usuário pedir. Desligue com `TaskStop` ao encerrar.
- **`MEMÓRIA: sem acesso ao remote`** significa que o vigia está cego: diga ao usuário e não trate o silêncio como ausência de novidade.
- Sem a ferramenta `Monitor`, não há vigia: vale a leitura no início de cada turno.

## 7. Varredura de uma sessão que já existe

Faça-a uma vez, logo depois de vincular uma sessão que já tem conversa acumulada (seção 1, passo 6), ou quando o usuário pedir. Para trazer à memória o que uma conversa já decidiu e constatou, siga [references/sweep.md](references/sweep.md): um subagente no modelo mais barato lê a transcrição e propõe os registros, você revisa a lista e grava em lote. Termine regravando o estado.

## 8. O que nunca fazer

- Editar, mover ou apagar arquivos de `registro/` e `estado/` à mão, ou rodar `git` no repositório da memória. Só o script escreve ali.
- Vincular a sessão a um time sem a resposta do usuário ou o brief do staff.
- Passar por cima de um `ERRO` de validação trocando o tipo do registro para um que não exija o campo.
- Tratar a memória como prova de entrega. Evidência se confere no Git, no card ou no ambiente.

`<script> check` confere a integridade: registro na pasta errada, commit que tocou mais de um time ou feito fora do script, registro alterado depois de gravado. Se a leitura avisar de problemas, rode-o e leve o resultado ao usuário antes de confiar no que leu.
