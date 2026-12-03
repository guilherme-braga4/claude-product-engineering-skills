# Handoff Product Design → Back-end · <produto> · <jornada ou recorte>

- **Versão do handoff:** v1 · <data>
- **PRD de referência:** <arquivo e versão, ou "sem PRD">
- **Inventário de telas de referência:** <arquivo e versão>
- **Preparado por:** <time ou sessão>

## Mudanças

| Data | Versão | O que mudou |
| :- | :- | :- |
| <data> | v1 | Primeira versão |

## Como preencher

- Diga o que a tela precisa, em linguagem de produto. Não proponha caminho de endpoint, nome de campo nem tabela. Uma sugestão do design cabe na coluna "Observação".
- Uma linha por necessidade. Os tipos são:
  - **mostrar:** informação que a tela exibe e que vem do servidor;
  - **enviar:** ação do usuário que precisa chegar ao servidor;
  - **acompanhar:** informação que muda enquanto a tela está aberta.
- Em "Quando", use: ao abrir, ao agir (diga qual ação) ou contínuo (diga enquanto o quê).
- A mesma necessidade em várias telas ocupa uma linha só, com todas as telas.
- Lista com busca, filtro ou muitas linhas: diga isso na observação.
- Estado da tela que depende do servidor (vazio, erro, sem acesso) entra na observação da necessidade. Estado resolvido no aparelho não gera necessidade.
- Tela que não precisa do servidor entra na seção 3, com o motivo.
- Regra que o PRD não cobre não se resolve aqui: vira dúvida na seção 4.
- Os ids `ND-001…` e `DD-01…` nunca são reutilizados. Id aposentado vai para a tabela do fim.

## 1. Telas do recorte

| Tela | Nome | Objetivo | UC / RF |
| :- | :- | :- | :- |
| <id da tela> | <nome> | <o que o usuário resolve nela> | <ids do PRD> |

## 2. Necessidades

| Id | Telas | Tipo | O que a tela precisa | Quando | UC / RF | Observação |
| :- | :- | :- | :- | :- | :- | :- |
| ND-001 | <ids> | mostrar | <informação, em linguagem de produto> | ao abrir | <ids> | <lista, filtro, estado que depende do servidor> |
| ND-002 | <ids> | enviar | <ação do usuário e o efeito esperado> | ao agir: <ação> | <ids> | |
| ND-003 | <ids> | acompanhar | <o que muda e o usuário precisa ver> | contínuo: <enquanto o quê> | <ids> | |

## 3. Telas sem necessidade de servidor

| Tela | Motivo |
| :- | :- |
| <id da tela> | <por exemplo: só navegação; conteúdo fixo do app; permissão do sistema> |

## 4. Dúvidas do design para o back-end

| Id | Tela | Dúvida | O que depende da resposta |
| :- | :- | :- | :- |
| DD-01 | <id> | <o que o design não sabe> | <tela, estado ou texto afetado> |

## Aposentados

| Id | Data | Motivo | Substituto |
| :- | :- | :- | :- |
