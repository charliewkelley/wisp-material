# Wisp Material

Light and dark themes for long coding sessions, built for low eye strain
without giving up readability. One OKLCH palette generates matching themes
for **Zed**, **Rex**, **Neovim** and **Xcode**.

- **No pure black or white.** Off-white and soft charcoal backgrounds cut
  glare and halation.
- **Moderate contrast.** Body text sits around 11:1 (APCA Lc 93 light,
  78 dark): comfortable, not harsh.
- **Minimal highlighting.** Only keywords, functions, types, strings,
  constants and comments get color. Variables, properties and punctuation
  stay close to plain text, so color marks structure instead of noise.
- **Even brightness.** Every syntax color has the same perceived
  lightness, so no token pulls your eye.
- **Day and evening.** The light theme is a crisp neutral for daylight;
  the dark theme is slightly warmer for after sunset. No bold anywhere.

## Install

Install everything at once:

```sh
curl -fsSL https://raw.githubusercontent.com/charliewkelley/wisp-material/main/install.sh | sh -s -- all
```

Or pick targets: `sh -s -- zed neovim`. From a clone, run
`./install.sh zed rex neovim xcode`.

### Zed

```sh
curl -fsSL --create-dirs -o ~/.config/zed/themes/wisp-material.json \
  https://raw.githubusercontent.com/charliewkelley/wisp-material/main/zed/themes/wisp-material.json
```

Then in `settings.json`:

```json
"theme": {
  "mode": "system",
  "light": "Wisp Material Light",
  "dark": "Wisp Material Dark"
}
```

The `zed/` folder is also a Zed extension: clone the repo and use
**zed: install dev extension** on `zed/`.

### Rex

```sh
curl -fsSL https://raw.githubusercontent.com/charliewkelley/wisp-material/main/install.sh | sh -s -- rex
```

This downloads both themes to `~/.config/rex/themes/`, and if Remote
Control is on (Settings > General), imports them and sets them for light
and dark mode. Otherwise run **Import Theme File** in Rex on each file,
then choose them under Settings > Light Theme / Dark Theme.

The files are standard Ghostty themes, so they also work in Ghostty
(`~/.config/ghostty/themes/`, then
`theme = light:Wisp Material Light,dark:Wisp Material Dark`).

### Neovim

```sh
curl -fsSL --create-dirs -o ~/.config/nvim/colors/wisp-material.lua \
  https://raw.githubusercontent.com/charliewkelley/wisp-material/main/neovim/colors/wisp-material.lua
```

Then in `init.lua`:

```lua
vim.cmd.colorscheme 'wisp-material'
```

One colorscheme covers both modes and follows `'background'`, which
Neovim sets from your terminal. Tree-sitter, LSP semantic tokens,
diagnostics, gitsigns, telescope, which-key, blink.cmp, fidget and
mini.nvim are themed, along with the 16 terminal colors.

### Xcode (27+)

```sh
curl -fsSL https://raw.githubusercontent.com/charliewkelley/wisp-material/main/install.sh | sh -s -- xcode
```

Restart Xcode. In Settings > Themes, pick **Wisp Material Light** while
macOS is in light mode and **Wisp Material Dark** in dark mode. Xcode
remembers one theme per mode and switches with the system.

## Palette

| Role | Light | Dark |
|---|---|---|
| Background | `#f5f7f9` | `#232221` |
| Text | `#31363c` | `#d8d3cc` |
| Comment | `#68796f` | `#a09f94` |
| Keyword | `#a4283a` | `#fe949d` |
| Function | `#0e5794` | `#97cbe5` |
| Type | `#026565` | `#9bcfc7` |
| String | `#29672e` | `#b7cc93` |
| Constant | `#88470d` | `#eeb88c` |
| Punctuation | `#575b60` | `#aeaaa5` |

## Customizing

Every theme is generated from the OKLCH values in `src/generate.py`
(lightness, chroma, hue). Edit the `light` / `dark` palettes there, then:

```sh
python3 src/generate.py
```

It rewrites `zed/`, `rex/`, `neovim/` and `xcode/`, and prints the
WCAG and APCA contrast of each color against the background so you can
keep the balance. The Neovim highlight groups live in
`src/nvim_template.lua`.
