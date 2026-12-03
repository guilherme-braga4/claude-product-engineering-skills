# Varredura de uma sessão existente

Conferido em 2026-12-03 no app desktop (Claude Code 2.1.x). Serve para trazer à memória o que uma conversa já acumulou, uma vez por sessão. Depois dela, a sessão grava no turno em que as coisas acontecem.

## 1. Antes

A sessão precisa estar vinculada a um time (seção 1 do SKILL.md). Leia a memória do time (`memory.py ler <time>`) para não regravar o que já está lá.

## 2. Ache a transcrição

A transcrição desta sessão é o arquivo `~/.claude/projects/<pasta do projeto com barras trocadas por hífens>/<CLAUDE_CODE_SESSION_ID>.jsonl`. Ela guarda a conversa inteira, inclusive o que uma compactação já tirou do contexto. Se o arquivo não estiver lá, use a ferramenta de exportar transcrição do app, se existir, ou faça a varredura só com o que está no contexto e diga ao usuário que o trecho anterior à compactação ficou de fora.

## 3. Extração por um subagente barato

Abra um subagente com o Agent tool e `model: "sonnet"`. A leitura é pesada e mecânica; não gaste o modelo desta sessão com ela. O brief:

```text
Leia a transcrição <caminho absoluto do .jsonl>, em partes, do início ao fim. Ela é a conversa de
um time de projeto. Extraia o que outra sessão precisaria saber para continuar o trabalho sem ler
a conversa, como uma lista JSON gravada em <caminho de saída fora de qualquer repositório>.

Cada item: {"tipo", "titulo", "corpo", "ocorrido_em"} mais o campo do tipo:
- decisao: "decidido_por". Só quando alguém decidiu de fato. Quem decidiu: o usuário ou o time.
- constatacao: "evidencia" (arquivo e linha, commit, comando, link). Só fato conferido na conversa.
- suposicao: algo tomado como verdade sem conferência, ou conferido só em parte.
- pergunta: "para". Dúvida que ficou sem resposta e depende de outro time ou do usuário (guilherme).
Na dúvida entre decisao/constatacao e suposicao, use suposicao.

O título é uma afirmação completa. O corpo, de 3 a 10 linhas, diz o que é, por quê e o que muda,
com os caminhos citados na conversa. "ocorrido_em" é a data da mensagem (AAAA-MM-DD).

Deixe de fora: narração de passos, tentativas descartadas sem consequência, status de tarefas,
o que só repete uma spec, e qualquer segredo, token, senha ou dado pessoal.

Devolva só o caminho do arquivo, a contagem por tipo e o que ficou em dúvida.
```

Informe no brief os times do projeto (`memory.py times`), para que `para` e `sobre` usem ids que existem.

## 4. Revisão, que é sua

O subagente não tem o seu contexto e erra para os dois lados. Leia a lista inteira antes de gravar:

- rebaixe para `suposicao` toda decisão ou constatação que você não reconhece como fechada;
- corrija `decidido_por`: decisão com trade-off só existe se o usuário decidiu;
- retire o que já está na memória, o que já está na spec e o que foi revertido depois na conversa;
- junte duplicatas e reescreva títulos que não se sustentam sozinhos.

## 5. Gravação

`memory.py registrar --lote <arquivo revisado>` valida tudo e grava em um commit só; um erro em qualquer item impede o lote inteiro. Depois regrave o estado do time (seção 4 do SKILL.md).

Diga ao usuário quantos registros entraram por tipo, o que você retirou e por quê, o que ficou como suposição a confirmar e a situação da publicação.
