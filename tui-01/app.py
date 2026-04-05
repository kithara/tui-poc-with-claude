"""
File Viewer & Navigator TUI
Built with Textual — a hello-world-that-actually-does-something.

Usage:
    python app.py [path]        # Open a directory or file
    python app.py               # Opens current directory

Keys:
    Up/Down, j/k   Navigate file tree
    Enter           Open file / expand directory
    /               Search within document
    Escape          Close search / clear
    q               Quit
"""

import sys
from pathlib import Path

from textual import on
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.reactive import reactive
from textual.document._document import Selection
from textual.widgets import (
    DirectoryTree,
    Footer,
    Header,
    Input,
    Static,
    TextArea,
)


class SearchBar(Input):
    """Search input that appears at the bottom of the viewer."""

    DEFAULT_CSS = """
    SearchBar {
        dock: bottom;
        display: none;
        height: 1;
        border: none;
        background: $surface;
        color: $text;
        border: tall $accent;
    }
    SearchBar.visible {
        display: block;
    }
    """


class StatusLine(Static):
    """Shows file path, size, and search match count."""

    DEFAULT_CSS = """
    StatusLine {
        dock: bottom;
        height: 1;
        background: $surface;
        color: $text-muted;
        padding: 0 1;
    }
    """


class FilteredDirectoryTree(DirectoryTree):
    """Directory tree that hides dotfiles and common junk."""

    def filter_paths(self, paths):
        hidden = {".git", ".DS_Store", "__pycache__", ".mypy_cache", "node_modules", ".venv", "venv"}
        return [
            p for p in paths
            if p.name not in hidden and not p.name.startswith(".")
        ]


class FileViewerApp(App):
    """A TUI file browser with text search."""

    CSS = """
    #main {
        width: 100%;
        height: 100%;
    }

    #sidebar {
        width: 30;
        min-width: 20;
        max-width: 50;
        height: 100%;
        border-right: solid $primary;
    }

    FilteredDirectoryTree {
        width: 100%;
        height: 100%;
    }

    #viewer-pane {
        width: 1fr;
        height: 100%;
    }

    #viewer {
        width: 100%;
        height: 1fr;
    }

    #welcome {
        width: 100%;
        height: 100%;
        content-align: center middle;
        color: $text-muted;
    }
    """

    TITLE = "File Viewer"
    SUB_TITLE = "Navigate, open, search"

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("slash", "toggle_search", "Search", key_display="/"),
        Binding("escape", "close_search", "Close search", show=False),
    ]

    current_file: reactive[str] = reactive("")
    match_count: reactive[int] = reactive(0)
    search_term: reactive[str] = reactive("")

    def __init__(self, start_path: str = "."):
        super().__init__()
        self.start_path = Path(start_path).resolve()

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal(id="main"):
            with Vertical(id="sidebar"):
                if self.start_path.is_file():
                    tree_path = self.start_path.parent
                else:
                    tree_path = self.start_path
                yield FilteredDirectoryTree(str(tree_path))
            with Vertical(id="viewer-pane"):
                yield Static(
                    "Select a file from the tree\n\n"
                    "  [b]Enter[/b]  Open file\n"
                    "  [b]/[/b]      Search text\n"
                    "  [b]q[/b]      Quit\n",
                    id="welcome",
                )
                yield TextArea(id="viewer", read_only=True)
                yield StatusLine("")
                yield SearchBar(placeholder="Search... (Escape to close)")
        yield Footer()

    def on_mount(self) -> None:
        viewer = self.query_one("#viewer", TextArea)
        viewer.display = False

        # If started with a file path, open it immediately
        if self.start_path.is_file():
            self._open_file(self.start_path)

    @on(DirectoryTree.FileSelected)
    def handle_file_selected(self, event: DirectoryTree.FileSelected) -> None:
        self._open_file(event.path)

    def _open_file(self, path: Path) -> None:
        viewer = self.query_one("#viewer", TextArea)
        welcome = self.query_one("#welcome", Static)
        status = self.query_one(StatusLine)

        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            content = f"Cannot read file: {e}"

        welcome.display = False
        viewer.display = True
        viewer.load_text(content)

        # Try to set language for syntax highlighting
        lang = self._guess_language(path)
        if lang:
            viewer.language = lang

        self.current_file = str(path)
        size = path.stat().st_size
        size_str = self._fmt_size(size)
        line_count = content.count("\n")
        status.update(f" {path.name}  |  {size_str}  |  {line_count:,} lines")
        self.sub_title = str(path)

    def _guess_language(self, path: Path) -> str | None:
        ext_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".jsx": "javascript",
            ".tsx": "typescript",
            ".rs": "rust",
            ".go": "go",
            ".rb": "ruby",
            ".sh": "bash",
            ".bash": "bash",
            ".zsh": "bash",
            ".json": "json",
            ".yaml": "yaml",
            ".yml": "yaml",
            ".toml": "toml",
            ".md": "markdown",
            ".html": "html",
            ".css": "css",
            ".sql": "sql",
            ".c": "c",
            ".cpp": "cpp",
            ".h": "c",
            ".java": "java",
            ".kt": "kotlin",
            ".swift": "swift",
        }
        return ext_map.get(path.suffix.lower())

    def _fmt_size(self, size: int) -> str:
        if size >= 1_048_576:
            return f"{size / 1_048_576:.1f} MB"
        if size >= 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size} B"

    # --- Search ---

    def action_toggle_search(self) -> None:
        search = self.query_one(SearchBar)
        search.add_class("visible")
        search.focus()

    def action_close_search(self) -> None:
        search = self.query_one(SearchBar)
        search.remove_class("visible")
        search.value = ""
        self.search_term = ""
        self.match_count = 0
        # Restore status
        if self.current_file:
            path = Path(self.current_file)
            if path.exists():
                size_str = self._fmt_size(path.stat().st_size)
                content = path.read_text(encoding="utf-8", errors="replace")
                line_count = content.count("\n")
                self.query_one(StatusLine).update(
                    f" {path.name}  |  {size_str}  |  {line_count:,} lines"
                )

    @on(Input.Submitted, "SearchBar")
    def handle_search(self, event: Input.Submitted) -> None:
        self._run_search(event.value)

    @on(Input.Changed, "SearchBar")
    def handle_search_live(self, event: Input.Changed) -> None:
        if event.value:
            self._run_search(event.value)

    def _run_search(self, term: str) -> None:
        if not term:
            return
        self.search_term = term
        viewer = self.query_one("#viewer", TextArea)
        text = viewer.text

        # Count matches
        lower_text = text.lower()
        lower_term = term.lower()
        count = lower_text.count(lower_term)
        self.match_count = count

        # Jump to first match
        search_bar = self.query_one(SearchBar)
        if count > 0:
            idx = lower_text.find(lower_term)
            if idx >= 0:
                line = text[:idx].count("\n")
                col = idx - text[:idx].rfind("\n") - 1
                viewer.move_cursor((line, col))
                viewer.selection = Selection(
                    start=(line, col),
                    end=(line, col + len(term)),
                )
                # Refocus search bar — viewer steals focus on selection change
                search_bar.focus()

        # Update status
        status = self.query_one(StatusLine)
        if count > 0:
            status.update(f' Searching: "{term}"  |  {count} match{"es" if count != 1 else ""}')
        else:
            status.update(f' Searching: "{term}"  |  no matches')


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "."
    if not Path(path).exists():
        print(f"Error: {path} does not exist", file=sys.stderr)
        sys.exit(1)
    app = FileViewerApp(start_path=path)
    app.run()


if __name__ == "__main__":
    main()
