# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository. `AGENTS.md` carries the same content for agents that read that file instead; keep the two files in sync.

## What this repository is

This is a personal, versioned source of Claude Code **skills** (not an application). Each top-level folder is a self-contained skill that Claude Code loads from `~/.claude/skills/` through a symlink to this clone (README.md lists the commands; they hardcode an absolute path, so use the real location of the clone). The folders use the `SKILL.md` layout shared by Claude Code and other skill runners; `agents/openai.yaml`, where present, adds metadata for OpenAI-style runners. There is no build, server, or app to run — the executable logic is a Python structural validator for one skill, the calculation script and local dashboard of `staff`, the memory script of `project-memory`, and the installer of `chat-flowchart`. Everything else is Markdown instructions that shape how the agent behaves when a skill is invoked in some *other* project's repository.

The sixteen skills (also documented in README.md and GUIA-SKILLS.md):

| Skill | Use when | Produces in the target project |
|---|---|---|
| `product-as-is` | Full AS-IS audit of an existing product before starting new work | `AS-IS.md`, `HANDOFF.md`, `EVOLUTION.md`, `COVERAGE.md`, `INVENTORY.md`, `EVIDENCE.md` and unit snapshots |
| `prd-from-discovery` | Turn Discovery/decisions into a verifiable PRD | A PRD following `prd-from-discovery/assets/PRD-TEMPLATE.md`, structurally validated |
| `high-level-engineering` | Turn a product need into architecture, decisions and implementation direction | Created/updated specs in the target project's `docs/`, decision records |
| `product-engineering-readiness` | Go/no-go release readiness decision crossing Product and Engineering | Verdict + approvable batches (`REVIEW.md`, `COVERAGE.md`, `ACTIONS.md`, `CHECKPOINT.md`) |
| `architecture-readiness` | Turn a Readiness diagnosis into architecture and engineering actions for approval | Dated snapshot (by default under `docs/architecture/snapshots/`) with ARCH AS-IS/TO-BE, `RELATORIO.md`, `MATRIZ-PRODUTO-ENGENHARIA.md`, `INCONSISTENCIAS.md`; canonical ARCHs updated with history preserved |
| `roadmap-executor-pre-check-deps` | PRD and Roadmap are approved and prerequisites must be closed before implementing (Plan mode) | Pre-check report following `roadmap-executor-pre-check-deps/assets/PRE-CHECK-REPORT-TEMPLATE.md`: verdict `PRONTO` / `PENDENTE` / `INCONCLUSIVO` plus continuity `CONTÍNUA NO TRECHO` / `COM CHECKPOINTS` |
| `api-endpoint-mapping` | Product Design has listed what each screen needs from the server and back-end must list the API endpoints at a high level | In the agreed output folder: `endpoints.md` (catalog with one-sentence purpose per endpoint), `cobertura.md` (need ↔ endpoint and screen → endpoints) and `perguntas-ao-design.md` |
| `roadmap-executor` | The released roadmap slice has a `PRONTO` pre-check and is authorized to run | One TaskPlan per phase, persisted execution agreement and state, implemented and tested code, evidence per gate |
| `valeti-jira-delivery` | A Valeti code delivery is started, resumed or closed (read by the code-producing skills as a sibling folder) | ROADMAP → Jira parent Task → TASKPLAN → Subtasks through Rovo MCP, the parent's branch and reconciliation of the user's cards |
| `chat-flowchart` | A long conversation accumulated reasoning the user wants to see at once | Flowchart of the conversation on the live Excalidraw canvas (installed by `chat-flowchart/install.sh`) |
| `orchestrator` | The user types `/orchestrator` to plan in the most capable model and run each task in its own executor session | Briefs, dispatch order, review by exception; owns the TaskPlan, never the Roadmap |
| `orchestrator-executor` | A session was opened by an orchestrator to run one task (loaded by the executor, not the user) | The task delivered inside the brief's scope, self-review and a status line |
| `staff` | The user types `/staff` to follow a whole project through its PRD and Roadmap, above the orchestrators | In the project's staff repository: official PRDs, one report per team, `ROADMAP.md`, daily reports, decisions, `staff.db`; plus a local dashboard |
| `project-stages` | The solution is known and the path to production must be organized (also used by orchestrators under a staff) | End-to-end stages with owner, observable exit criterion and range estimate |
| `trade-off` | An engineering choice has gains and losses and needs the user's decision | Alternatives, gains and losses, recommendation and the recorded decision |
| `project-memory` | A project is worked on from more than one machine or session and what each team knows must outlive the conversation (works with or without a staff) | In the project's memory repository: one immutable record per decision, finding, assumption, question or answer under `registro/<time>/`, and `estado/<time>.md` with where the team stands |

Recommended sequence across an initiative (README "Fluxo recomendado"): `product-as-is` → `prd-from-discovery` → `high-level-engineering` → `product-engineering-readiness` → `architecture-readiness` → `roadmap-executor-pre-check-deps` (Plan mode) → `roadmap-executor` → a new Readiness after implementation. `api-endpoint-mapping` is an optional step before `high-level-engineering`, used when Product Design hands off what each screen needs from the server; its approved catalog is input to the architecture work, not an API contract. Each skill's output is optional input to the next; none treats another skill's conclusion as automatically current proof. Two hard dependencies exist: `architecture-readiness` needs an identifiable PRD and Readiness execution, and `roadmap-executor` needs a `PRONTO` pre-check report (or an equivalent handoff for executions started before the pre-check skill existed). `product-engineering-readiness` invokes `architecture-readiness` by name before presenting batches, when it is installed and within the requested scope. README mentions a future `roadmap-executor-outage`; it does not exist, so do not reference it as available.

## Repository structure

Every skill folder follows the same convention. When editing a skill or adding a new one, complete the convention rather than inventing a new layout:

- `SKILL.md` — required. YAML frontmatter (`name`, `description`) followed by the operating instructions loaded when the skill triggers. `name` must equal the folder name: it is the slash command. The `description` drives automatic (implicit) invocation, so it must state precisely when to use and when *not* to use the skill.
- `MANUAL.md` — human-facing usage guide: when to invoke, minimum/recommended invocation text, what to expect, artifact locations. Present in the five older skills and in `api-endpoint-mapping` (whose manual also carries the ready-to-paste prompt that asks the design team for the handoff); the two roadmap skills and `valeti-jira-delivery` do not have one (README links their `SKILL.md` instead).
- `CONTEXT-COMPACTION.md` — two prompts (persist/reconcile state, then run `/compact`) used before compacting a long session under that skill. Present in the same five skills; the roadmap skills rely on their persisted report/state instead.
- `PROMPT.md` — only the two roadmap skills: a ready-to-paste prompt for a whole-roadmap run (pre-check in Plan mode, then execution after a `PRONTO` verdict). README's "Preparação e execução do Roadmap" points to both.
- `references/` — protocol documents that `SKILL.md` explicitly tells the reader to consult before specific steps: `product-as-is/references/snapshot-protocol.md`, `prd-from-discovery/references/authoring-protocol.md`, `product-engineering-readiness/references/{evidence-and-coverage,actions-and-approval,artifacts-and-resume,agent-team}.md`, `architecture-readiness/references/{snapshots,inconsistencies,traceability}.md`, `roadmap-executor-pre-check-deps/references/{dependency-scan,refinement}.md`, `roadmap-executor/references/{execution-agreement,phase-gates,runtime-validation}.md`, `project-memory/references/{record-contract,sweep}.md`. `high-level-engineering` has none.
- `assets/` — templates the skill fills in: `prd-from-discovery/assets/PRD-TEMPLATE.md`, `architecture-readiness/assets/{ARCH-AS-IS,ARCH-TO-BE,RELATORIO}-TEMPLATE.md`, `roadmap-executor-pre-check-deps/assets/PRE-CHECK-REPORT-TEMPLATE.md`, `roadmap-executor/assets/{TASKPLAN,EXECUTION-STATE}-TEMPLATE.md`, `api-endpoint-mapping/assets/{HANDOFF,ENDPOINTS,COBERTURA}-TEMPLATE.md`, `valeti-jira-delivery/assets/JIRA-DELIVERY-TEMPLATE.md`, `project-memory/assets/ESTADO-TEMPLATE.md`. The PRD and ARCH templates must keep their section order and numbering; the roadmap templates are adapted to the target project's existing records when there are any.
- `scripts/` + `tests/` — `prd-from-discovery`, `staff` and `project-memory` (see Commands below). `project-memory/scripts/memory.py` is the only writer of a project's memory; its tests simulate two machines sharing a bare remote. `staff/scripts/staff.py` imports `sections` and `entries` from `prd-from-discovery/scripts/validate_prd.py` as a sibling folder, and `staff/dashboard/index.html` is the single page its `serve` command delivers.
- `evals/evals.json` — `product-engineering-readiness` and `architecture-readiness`: scenario-based eval cases (`skill_name` plus an `evals` list) used to check the skill still behaves as intended; not unit tests.
- `agents/openai.yaml` — `high-level-engineering` and `architecture-readiness`: metadata for OpenAI-style skill runners (`interface.display_name`, `short_description`, `default_prompt`; optional `policy.allow_implicit_invocation`).
- `agents/<name>.md` — only `api-endpoint-mapping` (`agents/be-api-mapper.md`): the versioned definition of the Claude Code subagent the skill delegates to. It is installed by copying it to `~/.claude/agents/` (README has the command) and is also the worker protocol the skill follows in the main session when the agent is not installed, so the mapping rules live only there.

`docs/` at the repo root holds skill-development artifacts (currently `docs/prd-from-discovery/VALIDACAO.md`), not product documentation — this repo is the skill source itself; it has no product to document.

## Commands

The runnable code in this repo is the PRD structural validator, the staff script and the project-memory script (Python standard library only, compatible with 3.9).

Run its unit tests:
```bash
python3 -m unittest discover -s prd-from-discovery/tests
```

Validate a PRD file against the structural rules (used by `prd-from-discovery`'s workflow, invoked with the real target PRD path when the skill is executed against another project):
```bash
python3 prd-from-discovery/scripts/validate_prd.py <path-to-PRD.md>
python3 prd-from-discovery/scripts/validate_prd.py <path-to-PRD.md> --baseline <previous-PRD.md>
```
It also accepts `--json` and `--migration-only`; see `--help`. The validator only catches structural/ID/section-6 problems; it does not prove semantic coverage, business-rule immutability, correct acceptance, or human approval — those are judgment calls the skill instructions make explicit.

Run the staff tests, and use the script against a project's staff repository (never against this repo):
```bash
python3 -m unittest discover -s staff/tests
python3 staff/scripts/staff.py <init|prd-add|prd-check|ingest|calc|roadmap|report|degrau|decisao|serve> <staff-repo>
```
The calculation rules live in `staff/references/progress-and-forecast.md` and are covered by the tests; the dashboard and server are deliberately minimal.

Run the project-memory tests, and use the script against a project's memory repository (never against this repo):
```bash
python3 -m unittest discover -s project-memory/tests
python3 project-memory/scripts/memory.py <init|usar|projetos|maquina|times|time-add|vincular|quem|registrar|estado|ler|check|staff> ...
```
The write path (session-to-team binding, record validation, pull, commit and push with retry) is the part treated as core and is covered by the tests; the rest is deliberately minimal. The format lives only in `project-memory/references/record-contract.md`.

There is no lint or build step for this repository.

## Editing skills — conventions that matter

- **Language.** All skills are written in Portuguese (most also instruct the agent to answer in Portuguese unless asked otherwise), except `high-level-engineering`, which is written in English and answers in the user's language. `roadmap-executor` and `roadmap-executor-pre-check-deps` have English frontmatter descriptions over Portuguese bodies. Match the existing language of whatever you edit.
- **`SKILL.md` frontmatter drives auto-triggering.** The `description` must state both what the skill is for and what it explicitly does *not* replace — vague descriptions cause wrong implicit invocations in unrelated projects. Keep `name` equal to the folder name.
- **Write boundaries differ per skill; preserve them when editing instructions.**
  - `product-as-is` and `product-engineering-readiness` write only their own audit artifacts and never modify the target project's code, specs, or permissions as a side effect. Readiness executes code/spec changes only inside explicitly approved batches.
  - `roadmap-executor-pre-check-deps` works in Plan mode and changes nothing in the target project beyond its own report, which may stay in the runtime's plan file until exported.
  - `high-level-engineering` may create or update specs in the target project's `docs/` as part of its normal work.
  - `architecture-readiness` creates its snapshot artifacts and creates/updates the canonical ARCHs (preserving prior versions), but does not change the PRD, code, tests, configuration or environment; it prepares those as packages for approval.
  - `api-endpoint-mapping` writes only `endpoints.md`, `cobertura.md` and `perguntas-ao-design.md` in the agreed output folder; it never changes the PRD, the design handoff, design artifacts, specs or code, and it stays at the endpoint-list level (no data model, business rules or field-level contracts).
  - `roadmap-executor` is the skill that implements code, tests and integration in the target project — only within the released slice, under the persisted execution agreement, with a `PRONTO` pre-check report or an equivalent handoff.
  - `staff` writes only in the project's staff repository (official PRD copies, `times/guilherme.json`, decisions, reports, `ROADMAP.md`, `staff.db`); it never produces deliverables, TaskPlans or code, never changes PRD content and never decides a trade-off. Each orchestrator writes only its own `times/<time>.json` there. `project-stages` and `trade-off` write a file only when asked.
  - `project-memory` writes only in the project's memory repository (the staff repository, when a staff exists), only through `memory.py`, and only in the folder of the team the session is bound to: `registro/<time>/` and `estado/<time>.md`. A session is bound to a team only after the user confirms it (or a staff brief names it); creating a team, creating the memory and giving it a remote are the user's decisions. Records are never edited or deleted, only superseded. It never stores secrets or personal data and never touches the target project's specs or code; the optional `.project-memory.json` binding file in a product repository is written only when the user accepts it.
  - No skill edits the target project's `docs/TASKS.md` as a task queue; where present it is an automatic, append-only mirror of a local hook.
- **PRD structure is fixed.** `prd-from-discovery` enforces exactly eight numbered sections plus a final validation checklist, defined by `prd-from-discovery/assets/PRD-TEMPLATE.md` and enforced by `prd-from-discovery/references/authoring-protocol.md` and `prd-from-discovery/scripts/validate_prd.py`. Rule IDs (RN), use cases (UC), and functional requirements (RF) are never renumbered or recycled once meaning changes — a changed rule gets a new ID and the old one is retired, not reused.
- **Paired skills share a vocabulary; edit both sides together.** `roadmap-executor` §1 consumes the pre-check report's verdict (`PRONTO` / `PENDENTE` / `INCONCLUSIVO`), continuity (`CONTÍNUA NO TRECHO` / `COM CHECKPOINTS`) and the sections of `PRE-CHECK-REPORT-TEMPLATE.md`; the executor's TaskPlan cites PRD §6/§7 and its phase gates cite ARCH TO-BE §2, §8.1 and §9. `product-engineering-readiness` invokes `architecture-readiness` by name and hands it `REVIEW.md`, `COVERAGE.md`, `ACTIONS.md` and the checkpoint. `api-endpoint-mapping/SKILL.md`, its three templates and `agents/be-api-mapper.md` share the id prefixes (`ND-`, `DD-`, `EP-`, `Q-`), the need types (`mostrar` / `enviar` / `acompanhar`) and the output file names. `staff`, `orchestrator`, `project-stages` and `trade-off` share the report contract (`staff/references/report-contract.md` is its only definition), the task states (`prevista` / `em_execucao` / `concluida` / `bloqueada` / `descartada`), the requirement rungs, the status lines (`REPORTE` / `PERGUNTA` / `BLOQUEADO <time>`) and the rule that the Roadmap belongs to the staff while the TaskPlan belongs to the orchestrator; `roadmap-executor` and its pre-check read the staff's `ROADMAP.md` when a staff exists. `project-memory`, `orchestrator` (§11) and `staff` (`references/command.md`) share the memory contract (`project-memory/references/record-contract.md` is its only definition), the record types (`decisao` / `constatacao` / `suposicao` / `pergunta` / `resposta`), the team ids (the same in the memory and in `times/<time>.json`, with `staff` as the staff's own team and `guilherme` reserved for the user) and the callback line `MEMÓRIA <time>: atualizada`. Renaming a verdict, section, or artifact in one skill breaks the other.
- **Forecast rules are fixed.** Estimates are always a range with a contingency margin (`gordura`, default 30%, never below 10%), production is always the last stage, and percentages always carry numerator and denominator. `staff.py` enforces them; do not relax them in the instructions.
- **No secrets or per-project data belong in this repo.** README.md states explicitly: don't commit secrets, personal data, product snapshots, or reports from specific audited projects here — this repo is only the skill source, versioned separately from anything a skill produces when run against a target project.
- **After changing a skill**, validate its frontmatter and that its internal links resolve (README.md's own maintenance note). When adding a skill, also update README.md's table, install commands, command list and flow, plus this file and `AGENTS.md`.
