#!/usr/bin/env bash
# Instala a skill /chat-flowchart e registra o MCP do Excalidraw no Claude Code.
# Uso: ./install.sh   (macOS e Linux; no Windows, use o WSL ou os comandos manuais do README)
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd -P)"
DEST="$HOME/.claude/skills/chat-flowchart"

command -v claude >/dev/null || { echo "Claude Code não encontrado. Instale em https://claude.com/claude-code e rode de novo."; exit 1; }
command -v node >/dev/null || { echo "Node.js não encontrado. Instale o Node 20 ou mais novo (https://nodejs.org) e rode de novo."; exit 1; }
[ "$(node -p 'process.versions.node.split(".")[0]')" -ge 20 ] || { echo "O MCP do Excalidraw precisa do Node 20 ou mais novo; o seu é $(node -v)."; exit 1; }

# 1. Skill
mkdir -p "$DEST"
if [ "$(cd "$DEST" && pwd -P)" != "$SRC" ]; then
  cp "$SRC/SKILL.md" "$DEST/SKILL.md"
fi
echo "Skill instalada em $DEST"

# 2. MCP do Excalidraw
# O PATH vai junto porque o app desktop não herda o PATH do terminal (nvm, fnm, asdf).
NODE_DIR="$(dirname "$(command -v node)")"
if claude mcp get excalidraw >/dev/null 2>&1; then
  echo "MCP excalidraw já estava registrado; mantido como está."
else
  claude mcp add excalidraw --scope user \
    -e "PATH=$NODE_DIR:/usr/local/bin:/usr/bin:/bin" \
    -- "$NODE_DIR/npx" -y mcp-excalidraw-server
fi

# 3. Baixa o pacote agora, para a primeira sessão não esperar o download
"$NODE_DIR/npx" -y mcp-excalidraw-server status >/dev/null 2>&1 || true

echo
echo "Pronto. Abra uma sessão nova do Claude Code e, em qualquer conversa, digite /chat-flowchart"
echo "O desenho aparece ao vivo em http://127.0.0.1:3000"
