#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/cmdemulator"
BIN_DIR="$HOME/.local/bin"

command -v python3 >/dev/null 2>&1 || { echo "Python 3 is required."; exit 1; }
[[ -f "$SCRIPT_DIR/cmdemu.py" ]] || { echo "cmdemu.py must be beside install.sh."; exit 1; }

mkdir -p "$APP_DIR" "$BIN_DIR"
install -m 755 "$SCRIPT_DIR/cmdemu.py" "$APP_DIR/cmdemu.py"

cat > "$BIN_DIR/cmdemu" <<'LAUNCHER'
#!/usr/bin/env bash
exec python3 "${XDG_DATA_HOME:-$HOME/.local/share}/cmdemulator/cmdemu.py" "$@"
LAUNCHER
chmod 755 "$BIN_DIR/cmdemu"

echo
echo "CMDemu installed successfully."
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
  echo 'Add ~/.local/bin to PATH with:'
  echo 'echo '\''export PATH="$HOME/.local/bin:$PATH"'\'' >> ~/.bashrc'
  echo "Then run: source ~/.bashrc"
  echo "For Zsh, add the same line to ~/.zshrc."
else
  echo "Run CMDemu with: cmdemu"
fi

if command -v wine >/dev/null 2>&1 || command -v wine64 >/dev/null 2>&1; then
  echo "Wine detected: CMDemu will use Wine's cmd.exe backend."
else
  echo "Wine not detected: native compatibility mode will be used."
  echo "Install Wine for the broadest CMD compatibility."
fi
