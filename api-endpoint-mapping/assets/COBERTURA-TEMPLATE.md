# Cobertura necessidade ↔ endpoint · <produto> · <recorte>

- **Handoff de referência:** <arquivo e versão>
- **Catálogo de referência:** `endpoints.md`, estado <…>
- **Totais:** <n> necessidades · <n> com endpoint · <n> sem endpoint · <n> endpoints · <n> telas

## Mudanças

| Data | Versão do handoff | O que mudou |
| :- | :- | :- |
| <data> | v1 | Primeira versão |

## 1. Necessidade → endpoint

Uma linha por necessidade do recorte. Toda linha tem ao menos um endpoint ou o motivo de não ter.

| Necessidade | Telas | Tipo | Endpoints | Sem endpoint: motivo |
| :- | :- | :- | :- | :- |
| ND-001 | <ids> | mostrar | EP-001 | |
| ND-002 | <ids> | enviar | EP-002 | |
| ND-004 | <ids> | mostrar | | resolvido no aparelho: <o quê> |

Motivos aceitos para "sem endpoint": resolvido no aparelho, serviço de terceiro chamado direto pelo app, enviado pelo servidor sem chamada do app (notificação push ou mensagem), fora do recorte, aguardando resposta do design (com o id da pergunta).

## 2. Tela → endpoints

Uma linha por tela do recorte, na ordem do handoff.

| Tela | Nome | Endpoints |
| :- | :- | :- |
| <id> | <nome> | EP-001, EP-002 |
| <id> | <nome> | nenhum: tela sem necessidade de servidor |
