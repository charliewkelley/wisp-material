# Wisp Material

Light and dark themes for long coding sessions, built for low eye strain
without giving up readability. One OKLCH palette generates matching themes
for **Zed**, **Ghostty**, **Rex**, **Neovim** and **Xcode**, plus a
matching macOS wallpaper.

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

Each theme installs on its own with a few plain shell commands. Every
download URL below points at a file in this repo, so you can also clone
the repo and copy the files instead.

### Zed

```sh
mkdir -p ~/.config/zed/themes
curl -fsSL -o ~/.config/zed/themes/wisp-material.json \
  https://raw.githubusercontent.com/charliewkelley/wisp-material/main/zed/themes/wisp-material.json
```

Then add to `~/.config/zed/settings.json`:

```json
"theme": {
  "mode": "system",
  "light": "Wisp Material Light",
  "dark": "Wisp Material Dark"
}
```

The `zed/` folder is also a Zed extension: clone the repo and run
**zed: install dev extension** on `zed/`.

### Ghostty

```sh
mkdir -p ~/.config/ghostty/themes
curl -fsSL -o ~/.config/ghostty/themes/"Wisp Material Light" \
  "https://raw.githubusercontent.com/charliewkelley/wisp-material/main/ghostty/Wisp%20Material%20Light"
curl -fsSL -o ~/.config/ghostty/themes/"Wisp Material Dark" \
  "https://raw.githubusercontent.com/charliewkelley/wisp-material/main/ghostty/Wisp%20Material%20Dark"
```

Then add to `~/.config/ghostty/config`:

```
theme = light:Wisp Material Light,dark:Wisp Material Dark
```

### Rex

Rex imports Ghostty theme files. Download them:

```sh
mkdir -p ~/.config/rex/themes
curl -fsSL -o ~/.config/rex/themes/"Wisp Material Light" \
  "https://raw.githubusercontent.com/charliewkelley/wisp-material/main/rex/Wisp%20Material%20Light"
curl -fsSL -o ~/.config/rex/themes/"Wisp Material Dark" \
  "https://raw.githubusercontent.com/charliewkelley/wisp-material/main/rex/Wisp%20Material%20Dark"
```

Then, in Rex, run **Import Theme File** from the command palette for
each file, and choose them under Settings > Light Theme and Settings >
Dark Theme.

Or do the same from the shell (needs Settings > General > Remote Control
turned on):

```sh
rex do client.theme.import path="$HOME/.config/rex/themes/Wisp Material Light"
rex do client.theme.import path="$HOME/.config/rex/themes/Wisp Material Dark"
rex do client.setting.themes.light.palette value="Wisp Material Light"
rex do client.setting.themes.dark.palette value="Wisp Material Dark"
```

### Neovim

```sh
mkdir -p ~/.config/nvim/colors
curl -fsSL -o ~/.config/nvim/colors/wisp-material.lua \
  https://raw.githubusercontent.com/charliewkelley/wisp-material/main/neovim/colors/wisp-material.lua
```

Then add to `init.lua`:

```lua
vim.cmd.colorscheme 'wisp-material'
```

One colorscheme covers both modes and follows `'background'`, which
Neovim sets from your terminal. Tree-sitter, LSP semantic tokens,
diagnostics, gitsigns, telescope, which-key, blink.cmp, fidget and
mini.nvim are themed, along with the 16 terminal colors.

### Xcode (27+)

```sh
dir=~/Library/Developer/Xcode/UserData/FontAndColorThemes
mkdir -p "$dir"
curl -fsSL -o "$dir/Wisp Material Light.xcworkspacecolortheme" \
  "https://raw.githubusercontent.com/charliewkelley/wisp-material/main/xcode/Wisp%20Material%20Light.xcworkspacecolortheme"
curl -fsSL -o "$dir/Wisp Material Dark.xcworkspacecolortheme" \
  "https://raw.githubusercontent.com/charliewkelley/wisp-material/main/xcode/Wisp%20Material%20Dark.xcworkspacecolortheme"
```

Restart Xcode. In Settings > Themes, pick **Wisp Material Light** while
macOS is in light mode and **Wisp Material Dark** in dark mode. Xcode
remembers one theme per mode and switches with the system.

### Wallpaper (macOS)

`wallpaper/Wisp Material Halo.heic` is a dynamic wallpaper: a soft halo
of the palette colors that switches between light and dark with the
system.

```sh
mkdir -p ~/Pictures/Wallpapers
curl -fsSL -o ~/Pictures/Wallpapers/"Wisp Material Halo.heic" \
  "https://raw.githubusercontent.com/charliewkelley/wisp-material/main/wallpaper/Wisp%20Material%20Halo.heic"
```

Then choose it in System Settings > Wallpaper > Add Photo, and pick
**Automatic** so it follows light and dark mode.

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

It rewrites `zed/`, `ghostty/`, `rex/`, `neovim/` and `xcode/`, and prints the
WCAG and APCA contrast of each color against the background so you can
keep the balance. The Neovim highlight groups live in
`src/nvim_template.lua`.
