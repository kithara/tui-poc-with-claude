# CLI + TUI Hybrid Framework Research

## The Problem

Build command-line tools that work in two modes:
1. **Scriptable CLI** — `tool --flag value` for automation and piping
2. **Interactive TUI** — menus, forms, search, scrollable lists for human users

---

## Architecture Patterns

### Pattern 1: Wizard-Mode Fallback (Most Practical)

Parse args first. If required args are missing AND terminal is a TTY, fall back to interactive prompts.

```
Entry Point → Arg Parser → Missing args?
                              ├─ No  → Execute (non-interactive)
                              └─ Yes → Is TTY?
                                        ├─ Yes → Launch prompts/TUI
                                        └─ No  → Error: "missing --flag"
```

**Canonical example:** `gh` (GitHub CLI) — `gh pr create` without flags launches interactive prompts; with `--title "..." --body "..."` it runs silently.

**Stack:** Go + Cobra + survey/huh + Glamour
**Source:** https://github.com/cli/cli

### Pattern 2: Pure TUI (CLI flags configure startup only)

The tool always launches a full-screen TUI. CLI flags control initial config (context, namespace, theme).

**Examples:**
- `lazygit` — Go + gocui → https://github.com/jesseduffield/lazygit
- `k9s` — Go + tview → https://github.com/derailed/k9s
- `bottom` — Rust + ratatui → https://github.com/ClementTsang/bottom

### Pattern 3: CLI-First with TUI Subcommands

Normal CLI but certain subcommands launch interactive views.

**Examples:**
- `fzf` — piped TUI search component (`command | fzf`)
- `gh dash` — TUI dashboard extension for the CLI-based `gh`
- `gum` — TUI components as shell commands (`gum choose`, `gum input`, `gum filter`)
  → https://github.com/charmbracelet/gum

### Key Architecture Principles

1. **TTY detection is the branching point** — always check if stdin/stdout are a TTY
2. **Every interactive input must have a flag equivalent** — ensures scriptability
3. **Separate state from presentation** — core logic shouldn't know if input came from flags or prompts
4. **IO abstraction layer** — wrap stdin/stdout/stderr (like `gh`'s `iostreams` package)
5. **Accessible fallback** — degrade gracefully for screen readers / non-standard terminals

---

## Language & Framework Comparison

### Go — The Charm Stack (Current Leader in Mindshare)

| Library | Stars | Role |
|---------|-------|------|
| [Bubble Tea](https://github.com/charmbracelet/bubbletea) | ~29K | TUI framework (Elm architecture) |
| [Cobra](https://github.com/spf13/cobra) | ~39K | CLI argument parsing |
| [Bubbles](https://github.com/charmbracelet/bubbles) | ~6K | Pre-built TUI components |
| [Lip Gloss](https://github.com/charmbracelet/lipgloss) | ~8.5K | Terminal CSS-like styling |
| [Huh](https://github.com/charmbracelet/huh) | ~4K | Forms/prompts library |
| [Glamour](https://github.com/charmbracelet/glamour) | — | Markdown rendering |
| [tview](https://github.com/rivo/tview) | ~11K | Alternative widget-based TUI |

**Architecture:** Elm (Model-Update-View) — functional, predictable state management
**Strengths:** Single binary distribution. Most cohesive ecosystem. Corporate backing (Charmbracelet Inc). Huge community.
**Weaknesses:** Elm architecture can feel verbose for simple apps. Go's type system limitations.
**Notable apps:** glow, soft-serve, mods, wishlist, VHS, freeze
**Ecosystem site:** https://charm.sh

### Python — The Textualize Stack (Fastest Growing)

| Library | Stars | Role |
|---------|-------|------|
| [Rich](https://github.com/Textualize/rich) | ~50K | Rich terminal rendering |
| [Textual](https://github.com/Textualize/textual) | ~26K | Full TUI framework (CSS-like) |
| [Typer](https://github.com/tiangolo/typer) | ~16K | CLI parsing (type-hint driven) |
| [Click](https://github.com/pallets/click) | ~15K | CLI framework (decorator-based) |
| [prompt_toolkit](https://github.com/prompt-toolkit/python-prompt-toolkit) | ~9K | Interactive prompts / REPL |

**Architecture:** Widget-based with CSS-like styling, async-first
**Strengths:** Lowest learning curve. CSS for TUI is innovative. Textual Web can serve TUIs in browsers. Fastest development speed. Excellent snapshot testing.
**Weaknesses:** Python performance ceiling. Distribution requires Python runtime (PyInstaller/Nuitka help).
**Notable apps:** Trogon (auto-generate TUI from Click CLI), posting, toolong, Harlequin
**Docs:** https://textual.textualize.io

### Rust — Ratatui (Most Performant)

| Library | Stars | Role |
|---------|-------|------|
| [ratatui](https://github.com/ratatui/ratatui) | ~12K | TUI framework (immediate-mode) |
| [clap](https://github.com/clap-rs/clap) | ~14K | CLI argument parsing |
| [crossterm](https://github.com/crossterm-rs/crossterm) | ~3.5K | Cross-platform terminal backend |
| [dialoguer](https://github.com/console-rs/dialoguer) | ~2K | Interactive prompts |
| [inquire](https://github.com/mikaelmello/inquire) | — | Inquirer-style prompts |
| [indicatif](https://github.com/console-rs/indicatif) | ~4.5K | Progress bars / spinners |

**Architecture:** Immediate-mode rendering (rebuild frame each tick)
**Strengths:** Highest performance. Zero-cost abstractions. Single binary. Rust safety guarantees.
**Weaknesses:** Steepest learning curve. Slower development speed. Smaller community than Go/Python.
**Notable apps:** gitui, bottom, wiki-tui, taskwarrior-tui
**Docs:** https://ratatui.rs

### Node/TypeScript — Ink + Ecosystem (Mature but Fragmented)

| Library | Stars | Role |
|---------|-------|------|
| [Ink](https://github.com/vadimdemedes/ink) | ~27K | React for the terminal |
| [Commander.js](https://github.com/tj/commander.js) | ~27K | CLI argument parsing |
| [oclif](https://github.com/oclif/oclif) | ~9K | Full CLI framework (plugins) |
| [Inquirer.js](https://github.com/SBoudrias/Inquirer.js) | ~20K | Interactive prompts |
| [@clack/prompts](https://github.com/bombshell-dev/clack) | ~6K | Modern beautiful prompts |

**Architecture:** React components with Flexbox layout (via Yoga)
**Strengths:** Near-zero learning curve if you know React. Massive developer pool. npm ecosystem.
**Weaknesses:** Node startup overhead. Distribution complexity. Ecosystem fragmentation. Momentum has stalled relative to Go/Python.
**Notable apps:** Cloudflare Wrangler, Gatsby CLI, Prisma CLI, Twilio CLI

### Other Notable Options

| Library | Language | Stars | Notes |
|---------|----------|-------|-------|
| [FTXUI](https://github.com/ArthurSonzogni/FTXUI) | C++ | ~7.5K | Surprisingly nice API for C++ |
| [notcurses](https://github.com/dankamongmen/notcurses) | C | ~3.5K | Modern ncurses alt, supports images/video |
| [brick](https://hackage.haskell.org/package/brick) | Haskell | ~1.6K | Inspired Bubble Tea's design |

---

## Head-to-Head Comparison

| Dimension | Go (Bubble Tea) | Python (Textual) | Rust (ratatui) | Node (Ink) |
|---|---|---|---|---|
| **Architecture** | Elm (MVU) | Widget/CSS | Immediate-mode | React components |
| **Learning Curve** | Medium | Low-Medium | Steep | Low (if React) |
| **Performance** | High | Lowest | Highest | Medium |
| **Distribution** | Single binary | Requires runtime | Single binary | Requires runtime |
| **Dev Speed** | Medium | Fastest | Slowest | Fast |
| **Ecosystem Maturity** | Very High | High | High | High (fragmented) |
| **Windows Support** | Good | Good | Good (crossterm) | Good |
| **Web Serving** | Yes (Wish/SSH) | Yes (Textual Web) | No | No |
| **Corporate Backing** | Charmbracelet Inc | Textualize Ltd | Community | Community |

---

## Decision Matrix

| Use Case | Recommendation |
|---|---|
| Developer tool for broad distribution | **Go** (Bubble Tea) — single binary + huge ecosystem |
| Internal/team tooling in a Python shop | **Python** (Textual) — fastest dev, richest widgets |
| Performance-critical / systems tool | **Rust** (ratatui) — zero overhead |
| Team already knows React | **Node** (Ink) — but consider distribution cost |
| Simple CLI (no full TUI needed) | Any: Go (Cobra), Rust (clap), Python (Typer), Node (Commander) |

---

## Further Research Plan

### Phase 1: Hands-On Prototyping (Try the Top 3)

Build the same small app in each — e.g., a file browser with search + preview:

1. **Go + Charm stack**
   - Tutorial: https://charm.sh/blog/
   - Bubble Tea guide: https://github.com/charmbracelet/bubbletea/tree/master/tutorials
   - Huh forms examples: https://github.com/charmbracelet/huh/tree/main/examples
   - Study `gum` source as architecture reference: https://github.com/charmbracelet/gum

2. **Python + Textual**
   - Official tutorial: https://textual.textualize.io/tutorial/
   - Textual blog (architecture posts): https://textual.textualize.io/blog/
   - Trogon (auto-TUI from Click): https://github.com/Textualize/trogon
   - Study `posting` as architecture reference: https://github.com/darrenburns/posting

3. **Rust + ratatui**
   - Official book: https://ratatui.rs/tutorials/
   - Counter app tutorial: https://ratatui.rs/tutorials/counter-app/
   - Async tutorial: https://ratatui.rs/tutorials/async/
   - Study `gitui` as architecture reference: https://github.com/extrawurst/gitui

### Phase 2: Architecture Deep-Dives

4. **Study `gh` CLI hybrid architecture**
   - Source: https://github.com/cli/cli
   - Focus on `pkg/cmd/` — how each command branches between interactive and scripted mode
   - Study `pkg/iostreams/` — the IO abstraction layer

5. **Study the Elm Architecture for TUIs**
   - Original Elm guide: https://guide.elm-lang.org/architecture/
   - How Bubble Tea implements it: https://github.com/charmbracelet/bubbletea#tutorial
   - Haskell `brick` (the inspiration): https://github.com/jtdaugherty/brick

6. **Study component composition patterns**
   - Bubbles source: https://github.com/charmbracelet/bubbles
   - How to compose multiple Bubble Tea models into one app
   - Textual widget composition: https://textual.textualize.io/guide/widgets/

### Phase 3: Cross-Cutting Concerns

7. **Testing TUI apps**
   - Textual snapshot testing: https://textual.textualize.io/guide/testing/
   - Bubble Tea testing with `teatest`: https://github.com/charmbracelet/x/tree/main/exp/teatest
   - VHS for recording terminal demos: https://github.com/charmbracelet/vhs

8. **Distribution & packaging**
   - Go: `goreleaser` (https://goreleaser.com/) — builds, signs, publishes
   - Rust: `cargo-dist` (https://github.com/axodotdev/cargo-dist)
   - Python: PyInstaller, Nuitka, `pipx`
   - Node: `pkg`, `bun build --compile`, `deno compile`

9. **Accessibility & terminal compatibility**
   - Huh accessible mode: https://github.com/charmbracelet/huh#accessibility
   - Terminal capability detection
   - Color scheme / theme support across terminals

### Phase 4: Community & Ecosystem

10. **Curated lists and galleries**
    - Awesome TUIs: https://github.com/rothgar/awesome-tuis
    - Charm ecosystem: https://charm.sh
    - Textualize gallery: https://www.textualize.io/projects/
    - Ratatui showcase: https://github.com/ratatui/awesome-ratatui

11. **Community channels**
    - Charm Discord: https://charm.sh/chat
    - Ratatui Discord: linked from https://ratatui.rs
    - Textual Discord: linked from https://textual.textualize.io

---

## Key Trend Summary (2024-2026)

1. **Charm (Go) leads in overall mindshare** — most cohesive ecosystem, strongest brand
2. **Textual (Python) is the fastest-growing** — CSS-for-TUI and browser serving are genuinely innovative
3. **Ratatui (Rust) is the performance king** — chosen when speed matters or you're already in Rust
4. **Ink (Node) has plateaued** — still capable but losing momentum to Go and Python
5. **The Elm Architecture has won** — Model-Update-View is now the dominant pattern across ecosystems
6. **Single-binary distribution** gives Go and Rust a structural advantage for CLI tools
