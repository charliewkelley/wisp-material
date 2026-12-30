#!/bin/sh
# Install Wisp Material themes.
#
#   curl -fsSL https://raw.githubusercontent.com/charliewkelley/wisp-material/main/install.sh | sh -s -- all
#   ./install.sh zed neovim        # from a clone: installs from local files
#
# Targets: zed, rex, neovim, xcode, all
set -eu

REPO_RAW="${WISP_MATERIAL_RAW:-https://raw.githubusercontent.com/charliewkelley/wisp-material/main}"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"

# When run from a clone, copy local files; otherwise download them.
SRC_DIR=""
case "$0" in
  */install.sh | install.sh) SRC_DIR=$(cd "$(dirname "$0")" && pwd) ;;
esac

fetch() { # fetch <repo-relative path> <destination>
  mkdir -p "$(dirname "$2")"
  if [ -n "$SRC_DIR" ] && [ -f "$SRC_DIR/$1" ]; then
    cp "$SRC_DIR/$1" "$2"
  else
    curl -fsSL "$REPO_RAW/$(printf '%s' "$1" | sed 's/ /%20/g')" -o "$2"
  fi
  echo "  $2"
}

install_zed() {
  echo "Zed:"
  fetch "zed/themes/wisp-material.json" "$CONFIG/zed/themes/wisp-material.json"
  echo '  Set in settings.json: "theme": { "mode": "system", "light": "Wisp Material Light", "dark": "Wisp Material Dark" }'
}

install_rex() {
  echo "Rex:"
  for mode in Light Dark; do
    fetch "rex/Wisp Material $mode" "$CONFIG/rex/themes/Wisp Material $mode"
  done
  if command -v rex >/dev/null 2>&1 &&
    rex do client.theme.import path="$CONFIG/rex/themes/Wisp Material Light" >/dev/null 2>&1 &&
    rex do client.theme.import path="$CONFIG/rex/themes/Wisp Material Dark" >/dev/null 2>&1; then
    rex do client.setting.themes.light.palette value="Wisp Material Light" >/dev/null 2>&1 || true
    rex do client.setting.themes.dark.palette value="Wisp Material Dark" >/dev/null 2>&1 || true
    echo "  Imported into Rex and set for light and dark mode."
  else
    echo "  Import each file with Rex's \"Import Theme File\" command (or turn on"
    echo "  Settings > General > Remote Control and run this again)."
  fi
}

install_neovim() {
  echo "Neovim:"
  fetch "neovim/colors/wisp-material.lua" "$CONFIG/nvim/colors/wisp-material.lua"
  echo "  Add to init.lua: vim.cmd.colorscheme 'wisp-material'"
}

install_xcode() {
  echo "Xcode:"
  dir="$HOME/Library/Developer/Xcode/UserData/FontAndColorThemes"
  for mode in Light Dark; do
    fetch "xcode/Wisp Material $mode.xcworkspacecolortheme" "$dir/Wisp Material $mode.xcworkspacecolortheme"
  done
  echo "  Restart Xcode, then pick each theme in Settings > Themes while macOS is in that mode."
}

[ $# -eq 0 ] && set -- all
for target in "$@"; do
  case "$target" in
    zed) install_zed ;;
    rex) install_rex ;;
    neovim | nvim) install_neovim ;;
    xcode) install_xcode ;;
    all) install_zed; install_rex; install_neovim; install_xcode ;;
    *) echo "unknown target: $target (use zed, rex, neovim, xcode or all)" >&2; exit 1 ;;
  esac
done
