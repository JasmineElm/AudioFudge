import os
import re
from pathlib import Path
from typing import Any, Dict, Optional
import numpy as np

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import (
    Button,
    Checkbox,
    DirectoryTree,
    Input,
    Label,
    ListItem,
    ListView,
    Markdown,
    Select,
    Static,
)

from .logger import echo, set_log_file
from .tui_pages import ALGORITHMS


CATEGORIES = [
    (
        "Distortion",
        [
            "chebyshev",
            "waveshaper",
            "decimate",
            "cdp_distort",
            "sox_overdrive",
            "sox_contrast",
            "multiband_distortion",
            "lofi",
            "negative_audio",
            "tape_saturation",
            "variable_quantizer",
            "crusher",
        ],
    ),
    (
        "Dynamics",
        [
            "dynamics",
            "compand",
            "sox_mcompand",
            "amplitude",
            "compressor",
            "fractional_calculus_compressor",
            "topological_dynamics_compressor",
        ],
    ),
    (
        "Filters",
        [
            "cdp_filter",
            "moog_ladder",
            "convolve",
            "morphfilter",
            "sox_lowpass",
            "sox_highpass",
            "sox_equalizer",
            "sox_allpass",
            "sox_bandpass",
            "sox_bandreject",
            "sox_bass",
            "sox_treble",
            "sox_biquad",
            "sox_deemph",
            "sox_riaa",
            "sox_sinc",
            "sox_hilbert",
        ],
    ),
    (
        "Granular",
        [
            "granular",
            "cdp_texture",
            "recombine",
            "clouds_beatcutter",
            "clouds_diffuser",
            "clouds_corrugator",
            "bubbler",
            "glitch",
        ],
    ),
    (
        "Delay",
        [
            "delay",
            "feedforward",
            "pitchdelay",
            "tape_delay",
            "sox_echo",
            "sox_echoes",
        ],
    ),
    (
        "Reverb",
        [
            "moorer_reverb",
            "fdn_reverb",
            "freeverb",
            "sox_reverb",
            "clouds_reverb",
            "sitar_sympathetic_resonance",
        ],
    ),
    (
        "Modulation",
        [
            "ringmod",
            "sox_flanger",
            "sox_chorus",
            "sox_phaser",
            "sox_tremolo",
        ],
    ),
    (
        "Pitch & Time",
        [
            "paulstretch",
            "pitchshift",
            "sox_speed",
            "cdp_extend",
            "cdp_pitch",
            "cdp_repitch",
            "cdp_stretch",
            "auto_tune",
            "pitch_drift",
            "pitch_flutter",
            "temporal_gravity_warp",
        ],
    ),
    (
        "Spatial",
        [
            "binaural",
            "matrix",
            "stereo_width",
            "mono2stereo",
            "stereo2mono",
            "sox_oops",
            "stereo_rotation",
        ],
    ),
    (
        "Spectral",
        [
            "pvoc",
            "mutate",
            "cdp_blur",
            "cdp_combine",
            "cdp_formants",
            "cdp_focus",
            "cdp_hilite",
            "cdp_morph",
            "cdp_pvoc",
            "cdp_strange",
            "mammut",
            "mammut_multiply",
            "mammut_combsplit",
            "mammut_split_real_imag",
            "frequency_splicer",
            "melt_spectrum",
            "spectral_flow_compressor",
            "spectral_quantization",
            "cepstral",
            "flip_freq",
            "log_freq",
            "smear",
            "tarnish",
            "mindmachine",
            "extrapolate",
            "shrink",
            "percussion",
            "zoom",
            "contrast",
            "spectral_convolve",
            "spectral_envelope",
        ],
    ),
    (
        "Utility",
        [
            "autofudge",
            "image2sound2image",
            "sox_noiseprof",
            "sox_noisered",
            "reverse",
            "fracture",
            "stitch",
            "sox_pad",
            "sox_repeat",
            "sox_fade",
            "sox_silence",
            "sox_trim",
            "sox_dcshift",
            "resample",
            "time_slice",
        ],
    ),
]


def render_unicode_graph(values, width=16, height=4):
    import numpy as np

    n = len(values)
    if n == 0:
        return ""

    dot_width = width * 2
    dot_height = height * 4

    indices = np.linspace(0, n - 1, dot_width)
    x_vals = np.interp(indices, np.arange(n), values)

    max_val = np.max(np.abs(values))
    if max_val > 0:
        norm_vals = np.abs(x_vals) / max_val
    else:
        norm_vals = np.zeros_like(x_vals)

    grid = np.zeros((dot_height, dot_width), dtype=bool)
    for col in range(dot_width):
        row = int(round(norm_vals[col] * (dot_height - 1)))
        grid[row, col] = True

    lines = []
    for r in range(height - 1, -1, -1):
        line_chars = []
        for c in range(width):
            val = 0
            if grid[4 * r + 3, 2 * c + 0]:
                val |= 1
            if grid[4 * r + 2, 2 * c + 0]:
                val |= 2
            if grid[4 * r + 1, 2 * c + 0]:
                val |= 4
            if grid[4 * r + 0, 2 * c + 0]:
                val |= 64

            if grid[4 * r + 3, 2 * c + 1]:
                val |= 8
            if grid[4 * r + 2, 2 * c + 1]:
                val |= 16
            if grid[4 * r + 1, 2 * c + 1]:
                val |= 32
            if grid[4 * r + 0, 2 * c + 1]:
                val |= 128

            if val == 0:
                line_chars.append(" ")
            else:
                line_chars.append(chr(0x2800 + val))
        lines.append("".join(line_chars).rstrip())
    return "\n".join(lines)


class EnvelopeGraph(Label):
    """
    A custom widget that renders a Unicode character bar graph for an envelope shape and value.
    """

    def __init__(
        self, shape: str = "flat", value: float = 1.0, id: str = "", classes: str = ""
    ):
        merged = "envelope-graph " + classes if classes else "envelope-graph"
        super().__init__("", id=id, classes=merged)
        self.shape_name = shape
        self.value_val = value
        self.inverted = False
        self.maximized = False
        self.raw_curve: Optional[np.ndarray] = (
            None  # pre-computed curve (e.g. from audio_file)
        )
        self.tooltip = "Click to maximize/minimize preview"
        self.update_graph()

    def on_click(self) -> None:
        self.maximized = not self.maximized
        if self.maximized:
            self.add_class("maximized")
        else:
            self.remove_class("maximized")
        self.update_graph()

    def invert(self) -> None:
        self.inverted = not self.inverted
        self.update_graph()

    def update_graph(self):
        w = 40 if self.maximized else 16
        h = 8 if self.maximized else 4
        if self.raw_curve is not None:
            # Use a pre-computed curve (e.g. loaded from an audio file).
            from scipy.signal import resample as _resample

            curve = np.array(self.raw_curve, dtype=float)
            if len(curve) != w:
                curve = _resample(curve, w)
            curve = np.clip(curve, 0.0, None)
            peak = curve.max()
            if peak > 1e-9:
                curve /= peak
            if self.inverted:
                curve = 1.0 - curve
        else:
            try:
                lookup_shape = self.shape_name
                if self.inverted:
                    if lookup_shape == "none":
                        lookup_shape = "flat_inv"
                    else:
                        lookup_shape = f"{lookup_shape}_inv"
                from . import dsp_modules as dsp

                curve = dsp.parse_envelope(
                    (lookup_shape, self.value_val), w, default_val=1.0
                )
            except Exception:
                curve = np.ones(w) * self.value_val
                if self.inverted:
                    curve = 1.0 - curve
        self.update(render_unicode_graph(curve, width=w, height=h))


class FileField(Horizontal):
    """
    A custom horizontal widget containing a label, text input, and browse button.
    """

    def __init__(
        self,
        label: str,
        id: str,
        value: str = "",
        is_save: bool = False,
        tooltip: str = "",
    ):
        super().__init__(id=id)
        self.label_text = label
        self.is_save = is_save
        self.initial_value = value
        if tooltip:
            self.tooltip = tooltip

    def compose(self) -> ComposeResult:
        yield Label(self.label_text, id="label")
        yield Input(value=self.initial_value, id="input")
        yield Button("Browse", id="browse", variant="primary")

    @property
    def value(self) -> str:
        return self.query_one("#input", Input).value

    @value.setter
    def value(self, val: str) -> None:
        self.query_one("#input", Input).value = val


# -----------------------------------------------------------------------------
# 3. File Browser Modal Screen
# -----------------------------------------------------------------------------
def get_last_dir() -> str:
    state_file = os.path.expanduser("~/.audiofudge_state.json")
    if os.path.exists(state_file):
        try:
            import json

            with open(state_file, "r") as f:
                return json.load(f).get("last_dir", "~")
        except Exception:
            pass
    return "~"


def set_last_dir(path: str) -> None:
    state_file = os.path.expanduser("~/.audiofudge_state.json")
    try:
        import json

        state = {}
        if os.path.exists(state_file):
            with open(state_file, "r") as f:
                state = json.load(f)
        state["last_dir"] = path
        with open(state_file, "w") as f:
            json.dump(state, f)
    except Exception:
        pass


class FileBrowserModal(ModalScreen[Path]):
    """
    A standard popup modal to select input or output files.
    """

    CSS = """
    FileBrowserModal {
        align: center middle;
        background: $surface;
    }
    #dialog {
        padding: 1 2;
        width: 80%;
        height: 80%;
        border: thick $primary;
        background: $surface;
    }
    #tree-container {
        height: 1fr;
        border: solid $surface;
        margin: 1 0;
    }
    #buttons {
        height: 3;
        align: right middle;
    }
    #buttons Button {
        margin-left: 1;
    }
    """

    def __init__(self, start_path: Optional[str] = None, is_save: bool = False):
        super().__init__()
        if start_path is None or start_path == "~":
            start_path = get_last_dir()
        self.start_path = os.path.abspath(os.path.expanduser(start_path))
        self.is_save = is_save

    def compose(self) -> ComposeResult:
        action_name = "Save to" if self.is_save else "Select"
        yield Vertical(
            Label(f"{action_name} File: (Double-click file/dir to confirm selection)"),
            Container(DirectoryTree(self.start_path, id="tree"), id="tree-container"),
            *(
                [Input(placeholder="Filename (e.g. output.wav)", id="filename-input")]
                if self.is_save
                else []
            ),
            Horizontal(
                Button("Cancel", id="cancel", variant="error"),
                Button("Confirm Selection", id="confirm", variant="success"),
                id="buttons",
            ),
            id="dialog",
        )

    def on_directory_tree_file_selected(
        self, event: DirectoryTree.FileSelected
    ) -> None:
        self._dismiss_with_path(event.path)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.dismiss(None)
        elif event.button.id == "confirm":
            tree = self.query_one("#tree", DirectoryTree)
            if tree.cursor_node and tree.cursor_node.data:
                self._dismiss_with_path(tree.cursor_node.data.path)
            else:
                self.dismiss(None)

    def _dismiss_with_path(self, path: Path) -> None:
        if os.path.isdir(path):
            set_last_dir(str(path))
        else:
            set_last_dir(os.path.dirname(path))

        if self.is_save:
            filename = self.query_one("#filename-input", Input).value.strip()
            if filename:
                if os.path.isdir(path):
                    self.dismiss(Path(os.path.join(path, filename)))
                else:
                    self.dismiss(Path(os.path.join(os.path.dirname(path), filename)))
            else:
                self.dismiss(path)
        else:
            self.dismiss(path)


# -----------------------------------------------------------------------------
# 3.5 Help Modal Screen & Helper
# -----------------------------------------------------------------------------
def get_algo_documentation(algo_key: str) -> str:
    try:
        if not algo_key:
            return (
                "# AudioFudge Help\n\n"
                "No algorithm is currently selected.\n\n"
                "## Quick Start\n"
                "1. Choose an effect from the left sidebar.\n"
                "2. Set input and output files.\n"
                "3. Adjust parameters as needed.\n"
                "4. Click **Process Audio**.\n\n"
                "## Tips\n"
                "- Use `*` to open the command palette.\n"
                "- Click category headers to expand/collapse effect groups.\n"
                "- Click envelope previews to maximize/minimize graphs.\n"
            )

        from pathlib import Path

        doc_path = Path(__file__).resolve().parent.parent / "docs" / "functions.md"
        if not doc_path.exists():
            return f"Documentation file not found at {doc_path}."

        content = doc_path.read_text(encoding="utf-8")

        # Look for a line starting with "### " and containing "(algo_key)"
        # e.g., "### Phase Vocoder (`pvoc`)"
        lines = content.splitlines()
        start_idx = -1
        for idx, line in enumerate(lines):
            if line.startswith("### ") and (
                f"({algo_key})" in line or f"(`{algo_key}`)" in line
            ):
                start_idx = idx
                break

        if start_idx == -1:
            return f"No specific documentation found for algorithm '{algo_key}'."

        # Collect lines until the next line starting with "### "
        doc_lines: list[str] = []
        for line in lines[start_idx:]:
            if line.startswith("### ") and len(doc_lines) > 0:
                break
            doc_lines.append(line)

        return "\n".join(doc_lines).strip()
    except Exception as e:
        return f"Error loading documentation: {e}"


class HelpModal(ModalScreen[None]):
    """
    A popup modal showing algorithm documentation using the Markdown widget.
    """

    CSS = """
    HelpModal {
        align: center middle;
        background: $surface 80%;
    }
    #help-dialog {
        padding: 1 2;
        width: 85%;
        height: 85%;
        border: thick $primary;
        background: $surface;
    }
    #help-markdown {
        height: 1fr;
        overflow-y: scroll;
        border: solid $primary;
        margin: 1 0;
        padding: 1 2;
        background: $surface;
    }
    #help-buttons {
        height: 3;
        align: right middle;
    }
    """

    def __init__(self, markdown_text: str):
        super().__init__()
        self.markdown_text = markdown_text

    def compose(self) -> ComposeResult:
        yield Vertical(
            Label(
                "Algorithm Help & Parameter Documentation (Scroll with Arrow Keys/Mouse)"
            ),
            Markdown(self.markdown_text, id="help-markdown"),
            Horizontal(
                Button("Close", id="close-help-btn", variant="primary"),
                id="help-buttons",
            ),
            id="help-dialog",
        )

    def on_mount(self) -> None:
        self.query_one("#help-markdown").focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "close-help-btn":
            self.dismiss()


# -----------------------------------------------------------------------------
# 4. Main App Layout & Logic
# -----------------------------------------------------------------------------
class AudioFudgeTUI(App):
    TITLE = "AudioFudge"
    SUBTITLE = "TUI Interface"
    theme: str = "gruvbox"  # type: ignore

    CSS = """
    Screen {
        background: $background;
    }

    #top-bar {
        layout: horizontal;
        height: 3;
        align: left middle;
    }

    #title-label {
        background: $surface;
        color: $primary;
        text-align: center;
        text-style: bold;
        height: 100%;
        content-align: center middle;
        width: 1fr;
    }

    #top-bar #help-btn {
        background: $primary;
        color: $surface;
        text-style: bold;
        width: 5;
        height: 100%;
        min-width: 5;
        margin-right: 0;
    }

    #top-bar #palette-btn {
        background: $secondary;
        color: $surface;
        text-style: bold;
        width: 5;
        height: 100%;
        min-width: 5;
        margin-right: 0;
    }

    #top-bar #exit-btn {
        background: $error;
        color: $surface;
        text-style: bold;
        width: 5;
        height: 100%;
        min-width: 5;
        margin-right: 1;
    }

    #main-layout {
        height: 1fr;
    }

    #sidebar {
        width: 35;
        background: $surface;
        border-right: solid $primary;
    }

    #algo-toggle-all-btn {
        width: 100%;
        height: 3;
        margin: 0 1 0 1;
    }

    #content-area {
        width: 1fr;
        padding: 0 2;
    }

    #form-scroll {
        height: 1fr;
    }

    .section-header {
        text-style: bold;
        color: $secondary;
        margin-top: 1;
        margin-bottom: 1;
        border-bottom: solid $primary;
    }

    FileField {
        height: auto;
        margin-bottom: 1;
        align: left middle;
    }

    FileField Label {
        width: 20;
    }

    FileField Input {
        width: 1fr;
    }

    FileField Button {
        margin-left: 1;
    }

    .param-row {
        height: auto;
        margin-bottom: 1;
        align: left middle;
    }

    .param-label {
        width: 20;
    }

    .param-input {
        width: 1fr;
    }

    .param-input-half {
        width: 1fr;
        margin-right: 1;
    }

    .envelope-graph {
        background: $surface;
        color: $secondary;
        border: solid $primary;
        padding: 0 1;
        height: 4;
        width: 20;
        text-wrap: nowrap;
        content-align: center middle;
    }

    .envelope-graph.maximized {
        height: 8;
        width: 44;
    }

    .invert-btn {
        background: $primary;
        color: $surface;
        margin-right: 1;
        min-width: 8;
        height: 3;
    }


    .category-row {
        height: auto;
        min-height: 3;
        margin-bottom: 1;
        align: left middle;
    }
    .category-toggle {
        width: 1fr;
        min-width: 16;
    }
    .form-item {
        margin-bottom: 1;
    }

    #status-row {
        height: 5;
        margin-top: 1;
        align: left middle;
    }

    #process-btn {
        background: $primary;
        color: $surface;
        text-style: bold;
        width: 22;
        height: 100%;
        margin-right: 1;
    }

    #log-panel {
        width: 1fr;
        height: 100%;
        background: $surface 80%;
        border: solid $primary;
        padding: 0 1;
    }

    ListView > ListItem.group-header {
        background: $surface;
        color: $secondary;
        text-style: bold;
        opacity: 1.0;
        border-top: solid $primary;
        border-bottom: solid $primary;
    }

    .param-label-mini {
        width: 6;
        content-align: right middle;
    }

    .param-input-third {
        width: 1fr;
    }

    .envelope-browse-btn {
        min-width: 8;
        height: 3;
        margin-left: 1;
        display: none;
    }

    .envelope-browse-btn-visible {
        display: block;
    }

    .envelope-hidden {
        display: none;
    }

    #log-panel.log-error {
        color: $error;
        text-style: bold;
    }

    #log-panel.log-ok {
        color: $success;
        text-style: bold;
    }
    """

    def __init__(self):
        super().__init__()
        self.global_input = ""
        self.global_output = ""
        self.global_log_file = ""
        self.active_algo = None
        self.log_history = []
        self.category_expanded = {}
        for cat_title, _ in self._get_categories():
            self.category_expanded[self._safe_category_key(cat_title)] = False

    @staticmethod
    def _safe_category_key(cat_title: str) -> str:
        return re.sub(r"[^a-z0-9_-]", "_", cat_title.lower().replace(" ", "_"))

    def _get_categories(self):
        return CATEGORIES

    @staticmethod
    def _to_title_case(value: str) -> str:
        # Normalize simple lowercase identifiers (notably legacy SoX labels)
        # while preserving already-cased words and common acronyms.
        titled = value.title()
        titled = titled.replace("Sox", "SoX")
        titled = titled.replace("Cdp", "CDP")
        titled = titled.replace("Ms ", "MS ")
        titled = titled.replace("Fft", "FFT")
        titled = titled.replace("Hm", "HM")
        titled = titled.replace("Autofudge", "AutoFudge")
        return titled

    def _build_algo_list_items(self):
        list_items = []
        for cat_title, keys in self._get_categories():
            safe_cat = self._safe_category_key(cat_title)
            expanded = self.category_expanded.get(safe_cat, True)
            marker = "▼" if expanded else "▶"
            list_items.append(
                ListItem(
                    Label(f"[{marker} {self._to_title_case(cat_title)}]"),
                    id=f"header-{safe_cat}",
                    classes="group-header",
                )
            )
            if expanded:
                for k in keys:
                    if k in ALGORITHMS:
                        list_items.append(
                            ListItem(
                                Label(
                                    self._to_title_case(
                                        ALGORITHMS[k].get(
                                            "title", ALGORITHMS[k].get("name", k)
                                        )
                                    )
                                ),
                                id=f"list-{k}",
                            )
                        )
        return list_items

    def _all_categories_expanded(self) -> bool:
        return all(
            self.category_expanded.get(self._safe_category_key(cat_title), False)
            for cat_title, _ in self._get_categories()
        )

    def _set_all_categories_expanded(self, expanded: bool) -> None:
        for cat_title, _ in self._get_categories():
            self.category_expanded[self._safe_category_key(cat_title)] = expanded

    def _update_toggle_all_button_label(self) -> None:
        try:
            btn = self.query_one("#algo-toggle-all-btn", Button)
        except Exception:
            return
        btn.label = "Collapse All" if self._all_categories_expanded() else "Expand All"

    async def rebuild_algo_list(self) -> None:
        algo_list = self.query_one("#algo-list", ListView)
        await algo_list.remove_children()
        for item in self._build_algo_list_items():
            await algo_list.mount(item)
        self._update_toggle_all_button_label()

    def compose(self) -> ComposeResult:
        yield Horizontal(
            Label("AUDIOFUDGE", id="title-label"),
            Button("*", id="palette-btn", variant="primary"),
            Button("?", id="help-btn", variant="primary"),
            Button("X", id="exit-btn", variant="error"),
            id="top-bar",
        )

        list_items = self._build_algo_list_items()

        yield Horizontal(
            Vertical(
                Button("Expand All", id="algo-toggle-all-btn", variant="default"),
                ListView(*list_items, id="algo-list"),
                id="sidebar",
            ),
            Vertical(
                VerticalScroll(id="form-scroll"),
                Horizontal(
                    Button("Process Audio", id="process-btn", variant="success"),
                    Static("Ready.", id="log-panel"),
                    id="status-row",
                ),
                id="content-area",
            ),
            id="main-layout",
        )

    async def on_mount(self) -> None:
        scroll = self.query_one("#form-scroll", VerticalScroll)
        await scroll.remove_children()
        await scroll.mount(Label("Select an Algorithm", classes="section-header"))
        await scroll.mount(
            Static(
                "Choose an effect from the sidebar to load its parameters and file settings."
            )
        )
        btn = self.query_one("#process-btn", Button)
        btn.disabled = True
        self._update_toggle_all_button_label()
        # self.log_message("Ready")

    async def on_list_view_selected(self, event: ListView.Selected) -> None:
        if event.item and event.item.id:
            if event.item.id.startswith("header-"):
                cat_key = event.item.id.split("-", 1)[1]
                self.category_expanded[cat_key] = not self.category_expanded.get(
                    cat_key, True
                )
                await self.rebuild_algo_list()
                return

            if event.item.id.startswith("list-"):
                algo_key = event.item.id.split("-", 1)[1]
                self.active_algo = algo_key
                await self.rebuild_form(algo_key)
                btn = self.query_one("#process-btn", Button)
                btn.disabled = False
                btn.label = "Process Audio"

    async def rebuild_form(self, algo_key: str) -> None:
        scroll = self.query_one("#form-scroll", VerticalScroll)
        # Clear existing children safely and await completion to avoid duplicate ID issues
        await scroll.remove_children()

        config = ALGORITHMS[algo_key]

        algo_title = self._to_title_case(
            config.get("title", config.get("name", algo_key))
        )
        self.query_one("#title-label", Label).update(f"AUDIOFUDGE: {algo_title}")

        if algo_key == "image2sound2image":
            input_label = "Input File (Audio or Image) (Required):"
            output_label = "Output File (Audio or Image) (Required):"
        else:
            input_label = "Input Audio File"
            output_label = "Output Audio File"

        params = config.get("params", [])
        fracture_percent_default = False
        if algo_key in ("fracture", "autofudge"):
            for fracture_param in params:
                if fracture_param.get("name") == "percent":
                    fracture_percent_default = bool(
                        fracture_param.get("default", False)
                    )
                    break

        allow_params = [p for p in params if p["name"].startswith("allow_")]
        other_params = [p for p in params if not p["name"].startswith("allow_")]

        if allow_params:
            await scroll.mount(
                Label("Allowed Algorithm Categories:", classes="section-header")
            )
            row1_cbs = []
            row2_cbs = []
            for i, p in enumerate(allow_params):
                label_text = p["name"].replace("allow_", "").replace("_", " & ").title()
                if "Time" in label_text:
                    label_text = "Pitch & Time"
                cb = Checkbox(
                    label=label_text,
                    value=p["default"],
                    id=f"p-{p['name']}",
                    classes="category-toggle form-item",
                )
                if p.get("help"):
                    cb.tooltip = p["help"]
                if i < 5:
                    row1_cbs.append(cb)
                else:
                    row2_cbs.append(cb)

            await scroll.mount(Horizontal(*row1_cbs, classes="category-row"))
            if row2_cbs:
                await scroll.mount(Horizontal(*row2_cbs, classes="category-row"))

        first_param = True
        for p in other_params:
            p_name = p["name"]
            p_type = p["type"]
            p_default = p["default"]
            if algo_key == "autofudge" and p_name == "seed":
                import random

                p_default = random.randint(1, 999999)
            p_help = p.get("help", "")

            if algo_key == "stitch" and p_name == "file_b":
                continue
            if (
                algo_key == "fracture" or algo_key == "autofudge"
            ) and p_name == "percent":
                continue
            if algo_key == "autofudge" and p_name in ("min_fx", "max_fx"):
                continue

            if first_param:
                await scroll.mount(Static(" ", classes="param-spacer"))
                first_param = False

            if algo_key == "autofudge" and p_name == "steps":
                steps_row = Horizontal(
                    Label("Steps:", classes="param-label"),
                    Input(
                        value=str(p_default), id="p-steps", classes="param-input-third"
                    ),
                    Label("Min:", classes="param-label-mini", id="lbl-min_fx"),
                    Input(value="1", id="p-min_fx", classes="param-input-third"),
                    Label("Max:", classes="param-label-mini", id="lbl-max_fx"),
                    Input(value="4", id="p-max_fx", classes="param-input-third"),
                    classes="param-row",
                    id="row-steps-group",
                )
                if p_help:
                    steps_row.tooltip = p_help
                await scroll.mount(steps_row)
                continue

            ctrl_id = f"p-{p_name}"
            display_label = p_name.replace("_", " ").title()

            if p_type == "bool":
                cb = Checkbox(
                    label=display_label,
                    value=p_default,
                    id=ctrl_id,
                    classes="form-item",
                )
                if p_help:
                    cb.tooltip = p_help
                await scroll.mount(cb)
            elif p_type == "choice":
                options = [(c, c) for c in p["choices"]]
                row = Horizontal(
                    Label(f"{display_label}:", classes="param-label"),
                    Select(options, value=p_default, id=ctrl_id, classes="param-input"),
                    id=f"row-{ctrl_id}",
                    classes="param-row",
                )
                if p_help:
                    row.tooltip = p_help
                await scroll.mount(row)
            elif p_type == "file":
                await scroll.mount(
                    FileField(
                        display_label, id=f"f-{p_name}", is_save=False, tooltip=p_help
                    )
                )
            elif p_type in ("float", "int"):
                row = Horizontal(
                    Label(f"{display_label}:", classes="param-label"),
                    Input(value=str(p_default), id=ctrl_id, classes="param-input"),
                    id=f"row-{ctrl_id}",
                    classes="param-row",
                )
                if p_help:
                    row.tooltip = p_help
                await scroll.mount(row)
            elif p_type in ("str", "string"):
                row = Horizontal(
                    Label(f"{display_label}:", classes="param-label"),
                    Input(value=str(p_default), id=ctrl_id, classes="param-input"),
                    id=f"row-{ctrl_id}",
                    classes="param-row",
                )
                if p_help:
                    row.tooltip = p_help
                await scroll.mount(row)
            elif p_type == "envelope":
                shapes = [
                    "none",
                    "parabolic",
                    "sine",
                    "random",
                    "linear_rise",
                    "linear_fall",
                    "exponential_decay",
                    "exponential_rise",
                    "sigmoid",
                    "logarithmic",
                    "triangle",
                    "bounce",
                    "audio_file",
                ]
                options = [(s, s) for s in shapes]
                fracture_options = [
                    ("none", "none"),
                    ("parabolic", "parabolic"),
                    ("sine", "sine"),
                    ("random", "random"),
                    ("linear_rise", "linear_rise"),
                    ("linear_fall", "linear_fall"),
                    ("exponential_decay", "exponential_decay"),
                    ("exponential_rise", "exponential_rise"),
                    ("sigmoid", "sigmoid"),
                    ("logarithmic", "logarithmic"),
                    ("triangle", "triangle"),
                    ("bounce", "bounce"),
                ]

                # Align the shape/curve selector dropdown next to the preview graph/algorithm label for all envelope parameters.
                if (
                    algo_key == "fracture" or algo_key == "autofudge"
                ) and p_name == "length_ms":
                    row = Horizontal(
                        Label("Length:", classes="param-label"),
                        Input(
                            value=str(p_default),
                            id=f"p-{p_name}-value",
                            classes="param-input",
                        ),
                        Button(
                            "%" if fracture_percent_default else "Ms",
                            id="p-percent-toggle",
                            variant="default",
                        ),
                        id=f"row-{ctrl_id}-val",
                        classes="param-row",
                    )
                else:
                    row = Horizontal(
                        Label(
                            f"{display_label}:",
                            id=f"p-{p_name}-label",
                            classes="param-label",
                        ),
                        Input(
                            value=str(p_default),
                            id=f"p-{p_name}-value",
                            classes="param-input",
                            placeholder="value",
                        ),
                        Button(
                            "Browse",
                            id=f"p-{p_name}-browse",
                            variant="default",
                            classes="envelope-browse-btn",
                        ),
                        id=f"row-{ctrl_id}-val",
                        classes="param-row",
                    )
                if p_help:
                    row.tooltip = p_help
                await scroll.mount(row)

                graph_row = Horizontal(
                    Label("Shape:", classes="param-label"),
                    Select(
                        fracture_options
                        if (algo_key == "fracture" or algo_key == "autofudge")
                        else options,
                        value="none",
                        id=f"p-{p_name}-shape",
                        classes="param-input-half",
                    ),
                    Button(
                        "Invert",
                        id=f"p-{p_name}-invert",
                        variant="default",
                        classes="invert-btn envelope-hidden",
                    ),
                    EnvelopeGraph(
                        shape="none",
                        value=float(p_default) if p_default else 0.0,
                        id=f"p-{p_name}-graph",
                        classes="envelope-hidden",
                    ),
                    id=f"row-{ctrl_id}-graph",
                    classes="param-row",
                )
                await scroll.mount(graph_row)

        await scroll.mount(
            FileField(input_label, id="f-input_path", value=self.global_input)
        )
        if algo_key == "stitch":
            await scroll.mount(
                FileField(
                    "Input Audio File 2",
                    id="f-file_b",
                    is_save=False,
                    tooltip="Second audio file to stitch",
                )
            )
        await scroll.mount(
            FileField(
                output_label, id="f-output_path", value=self.global_output, is_save=True
            )
        )
        await scroll.mount(
            FileField(
                "Log File (Optional)",
                id="f-log_path",
                value=self.global_log_file,
                is_save=True,
                tooltip="Save all logs to this file",
            )
        )

        self._sync_autofudge_fracture_visibility()
        self._sync_autofudge_steps_visibility()

    def _sync_autofudge_fracture_visibility(self) -> None:
        if self.active_algo != "autofudge":
            return

        try:
            fracture_enabled = self.query_one("#p-fracture", Checkbox).value

            # Row parameters to hide/show based on fracture check
            stitch_mode_row = self.query_one("#row-p-stitch_mode", Horizontal)
            split_by_row = self.query_one("#row-p-split_by", Horizontal)
            threshold_db_row = self.query_one("#row-p-threshold_db", Horizontal)
            start_time_row = self.query_one("#row-p-start_time", Horizontal)
            duration_row = self.query_one("#row-p-duration", Horizontal)

            # Envelope rows for length_ms
            length_ms_val_row = self.query_one("#row-p-length_ms-val", Horizontal)
            length_ms_graph_row = self.query_one("#row-p-length_ms-graph", Horizontal)

            # First set visibility of main controls
            stitch_mode_row.display = fracture_enabled
            split_by_row.display = fracture_enabled
            start_time_row.display = fracture_enabled
            duration_row.display = fracture_enabled

            if not fracture_enabled:
                threshold_db_row.display = False
                length_ms_val_row.display = False
                length_ms_graph_row.display = False
            else:
                split_by = self.query_one("#p-split_by", Select).value

                show_length = split_by == "length" or split_by == "random"
                show_threshold = split_by in ("threshold", "vad", "random")

                # Toggle sub-parameters based on split_by choice
                length_ms_val_row.display = show_length
                length_ms_graph_row.display = show_length

                threshold_db_row.display = show_threshold

        except Exception:
            # Form may be rebuilding; ignore transient lookup errors.
            return

    def _sync_autofudge_steps_visibility(self) -> None:
        if self.active_algo != "autofudge":
            return

        try:
            steps_val = self.query_one("#p-steps", Input).value.strip()
            is_zero = steps_val == "0" or steps_val == ""
            self.query_one("#lbl-min_fx").display = is_zero
            self.query_one("#p-min_fx").display = is_zero
            self.query_one("#lbl-max_fx").display = is_zero
            self.query_one("#p-max_fx").display = is_zero
        except Exception:
            # Form may be rebuilding; ignore transient lookup errors.
            return

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "process-btn":
            self.start_processing()
        elif event.button.id == "algo-toggle-all-btn":
            self._set_all_categories_expanded(not self._all_categories_expanded())
            await self.rebuild_algo_list()
        elif event.button.id == "exit-btn":
            self.exit()
        elif event.button.id == "palette-btn":
            await self.run_action("command_palette")
        if event.button.id == "help-btn":
            help_text = get_algo_documentation(self.active_algo or "")
            self.push_screen(HelpModal(help_text))
        elif event.button.id == "p-percent-toggle":
            event.button.label = "%" if str(event.button.label) == "Ms" else "Ms"
        elif (
            event.button.id
            and event.button.id.startswith("p-")
            and event.button.id.endswith("-invert")
        ):
            p_name = event.button.id[2:-7]
            try:
                graph = self.query_one(f"#p-{p_name}-graph", EnvelopeGraph)
                graph.invert()
                event.button.variant = "success" if graph.inverted else "default"
            except Exception:
                pass
        elif event.button.id == "browse":
            # Identify which FileField we are in
            parent = event.button.parent
            if isinstance(parent, FileField):
                is_save = parent.is_save
                # Trigger file browser modal
                self.push_screen(
                    FileBrowserModal(is_save=is_save),
                    callback=lambda path: self.handle_file_selected(parent, path),
                )
        elif (
            event.button.id
            and event.button.id.startswith("p-")
            and event.button.id.endswith("-browse")
        ):
            # Envelope audio_file Browse button: open file browser and write
            # the selected path into the corresponding envelope value Input.
            p_name = event.button.id[2:-7]  # strip "p-" prefix and "-browse" suffix

            def _set_envelope_path(path: Optional[Path]) -> None:
                if path is not None:
                    try:
                        val_input = self.query_one(f"#p-{p_name}-value", Input)
                        val_input.value = str(path.absolute())
                    except Exception:
                        pass

            self.push_screen(
                FileBrowserModal(is_save=False),
                callback=_set_envelope_path,
            )

    def handle_file_selected(
        self, parent_widget: FileField, path: Optional[Path]
    ) -> None:
        if path:
            path_str = str(path.absolute())
            parent_widget.value = path_str
            # Cache inputs/outputs
            if parent_widget.id == "f-input_path":
                self.global_input = path_str
            elif parent_widget.id == "f-output_path":
                self.global_output = path_str
            elif parent_widget.id == "f-log_path":
                self.global_log_file = path_str

    def log_message(
        self, message: str, is_error: bool = False, clear: bool = False
    ) -> None:
        panel = self.query_one("#log-panel", Static)
        if clear:
            self.log_history = []

        formatted_message = f"ERROR: {message}" if is_error else message
        self.log_history.append(formatted_message)

        full_text = "\n".join(self.log_history)
        panel.update(full_text)

        if any(m.startswith("ERROR") for m in self.log_history):
            panel.remove_class("log-ok")
            panel.add_class("log-error")
        else:
            panel.remove_class("log-error")
            panel.remove_class("log-ok")

        # Write to log file if set
        try:
            log_file_val = self.query_one("#f-log_path", FileField).value.strip()
            if log_file_val:
                set_log_file(log_file_val)
                echo(message, err=is_error, no_print=True)
        except Exception:
            pass

    def start_processing(self) -> None:
        if not self.active_algo:
            self.log_message("Select an algorithm before processing.", is_error=True)
            return

        # 1. Fetch Global files
        try:
            in_file = self.query_one("#f-input_path", FileField).value.strip()
            out_file = self.query_one("#f-output_path", FileField).value.strip()
        except Exception:
            self.log_message("Input/Output file fields are not present.", is_error=True)
            return

        if not in_file or not out_file:
            self.log_message("Input and Output files are required.", is_error=True)
            return

        if not os.path.exists(in_file):
            self.log_message(f"Input file does not exist: {in_file}", is_error=True)
            return

        # 2. Fetch Params
        config = ALGORITHMS[self.active_algo]
        func_args = {}

        # Handle specific name requirements for standard dsp inputs (e.g. source_path/in_path)
        first_arg = "in_path"
        if self.active_algo == "mutate":
            first_arg = "source_path"
        elif self.active_algo == "stitch":
            first_arg = "in_path_a"
        func_args[first_arg] = in_file

        if self.active_algo == "mutate":
            func_args["out_path"] = out_file
        else:
            func_args["out_path"] = out_file

        for p in config.get("params", []):
            p_name = p["name"]
            p_type = p.get("type", "float")
            param_key = p.get("param_map", p_name)
            val: Any = None

            if p_type == "file":
                try:
                    val = self.query_one(f"#f-{p_name}", FileField).value.strip()
                except Exception:
                    val = ""
                if not val and param_key in (
                    "filter_path",
                    "target_path",
                    "modulator_path",
                    "in_path_b",
                    "multiply_path",
                ):
                    self.log_message(
                        f"Secondary file '{p_name}' is required for this algorithm.",
                        is_error=True,
                    )
                    return
                func_args[param_key] = val
            else:
                ctrl_id = f"p-{p_name}"
                try:
                    if p_type == "bool":
                        if (
                            self.active_algo == "fracture"
                            or self.active_algo == "autofudge"
                        ) and p_name == "percent":
                            val = (
                                str(self.query_one("#p-percent-toggle", Button).label)
                                == "%"
                            )
                        else:
                            val = self.query_one(f"#{ctrl_id}", Checkbox).value
                    elif p_type == "choice":
                        val = self.query_one(f"#{ctrl_id}", Select).value
                        if val == Select.BLANK:
                            continue
                        # Convert choices like fft_size to integers if function expects it
                        if p_name in ("fft_size", "overlap", "lifter_coeff", "heads"):
                            val = int(str(val))
                    elif p_type == "float":
                        txt = self.query_one(f"#{ctrl_id}", Input).value.strip()
                        val = float(txt)
                    elif p_type == "int":
                        txt = self.query_one(f"#{ctrl_id}", Input).value.strip()
                        if txt == "" and p_name in ("seed", "size_seed"):
                            val = None
                        else:
                            val = int(txt)
                    elif p_type in ("str", "string"):
                        val = self.query_one(f"#{ctrl_id}", Input).value.strip()
                    elif p_type == "envelope":
                        shape = self.query_one(f"#p-{p_name}-shape", Select).value
                        txt = self.query_one(f"#p-{p_name}-value", Input).value.strip()
                        try:
                            graph = self.query_one(f"#p-{p_name}-graph", EnvelopeGraph)
                            if graph.inverted:
                                if shape == "none":
                                    shape = "flat_inv"
                                else:
                                    shape = f"{shape}_inv"
                        except Exception:
                            pass
                        val = (
                            shape,
                            txt
                            if str(shape) == "audio_file"
                            else (float(txt) if txt else 0.0),
                        )
                except ValueError:
                    self.log_message(
                        f"Invalid numeric input value for '{p_name}'.", is_error=True
                    )
                    return
                except Exception as e:
                    self.log_message(
                        f"Error reading parameter '{p_name}': {e}", is_error=True
                    )
                    return

                # Special parses
                if p_name == "harmonics":
                    try:
                        val = [float(h.strip()) for h in str(val).split(",")]
                    except Exception:
                        self.log_message(
                            "Harmonics must be a comma-separated list of dB values (e.g. 0,-12,-20)",
                            is_error=True,
                        )
                        return

                # Check for high_band None mapping
                if p_name == "high_band" and val == "":
                    val = None
                elif p_name == "high_band" and val is not None:
                    try:
                        val = int(str(val))
                    except ValueError:
                        self.log_message(
                            "high_band must be an integer or empty.", is_error=True
                        )
                        return

                if p_name == "target_sr":
                    if val == "":
                        val = None
                    else:
                        try:
                            val = int(str(val))
                        except ValueError:
                            self.log_message(
                                "target_sr must be an integer or empty.", is_error=True
                            )
                            return
                elif p_name == "target_bit_depth":
                    if val == "highest":
                        val = None
                    else:
                        try:
                            val = int(str(val))
                        except ValueError:
                            self.log_message(
                                "target_bit_depth must be an integer or empty.",
                                is_error=True,
                            )
                            return

                func_args[param_key] = val

        # 3. Disable button & trigger worker thread
        self.log_message("Processing DSP algorithm in background...", clear=True)
        btn = self.query_one("#process-btn", Button)
        btn.disabled = True
        btn.label = "Processing..."

        # Launch worker
        self.run_worker(self.execute_dsp_worker(config["func"], func_args), thread=True)

    async def execute_dsp_worker(self, func: Any, args: Dict[str, Any]) -> None:
        if isinstance(func, str):
            from . import dsp_modules as dsp

            func = getattr(dsp, func)
        try:
            in_path = args.get("input_path") or args.get("in_path")
            out_path = args.get("output_path") or args.get("out_path")

            if in_path:
                if os.path.exists(in_path):
                    self.call_from_thread(self.log_message, f"Input loaded: {in_path}")
                else:
                    self.call_from_thread(
                        self.log_message, f"Input missing: {in_path}", True
                    )

            # Run in worker thread
            import contextlib
            import io

            class TUIStream(io.StringIO):
                def __init__(self, tui_app):
                    super().__init__()
                    self.tui_app = tui_app
                    self.buf = ""

                def write(self, s: str) -> int:
                    self.buf += s
                    while "\n" in self.buf:
                        line, self.buf = self.buf.split("\n", 1)
                        line = line.strip()
                        if line:
                            if (
                                line.startswith("[Step")
                                or line.startswith("Fracturing")
                                or line.startswith("Stitching")
                                or line.startswith("Error")
                            ):
                                self.tui_app.call_from_thread(
                                    self.tui_app.log_message, line
                                )
                    return len(s)

            with contextlib.redirect_stdout(TUIStream(self)):
                func(**args)

            if out_path:
                if os.path.exists(out_path):
                    self.call_from_thread(
                        self.log_message, f"Output created: {out_path}"
                    )
                else:
                    self.call_from_thread(
                        self.log_message, f"Output missing: {out_path}", True
                    )

            self.call_from_thread(self.on_processing_success)
        except Exception as e:
            self.call_from_thread(self.on_processing_error, str(e))

    def on_processing_success(self) -> None:
        btn = self.query_one("#process-btn", Button)
        btn.disabled = False
        btn.label = "Process Audio"
        self.log_message("DSP Processing Completed Successfully!")

    def on_processing_error(self, err_msg: str) -> None:
        btn = self.query_one("#process-btn", Button)
        btn.disabled = False
        btn.label = "Process Audio"
        self.log_message(err_msg, is_error=True)

    def on_input_changed(self, event: Input.Changed) -> None:
        self.update_envelopes_ui()
        if event.input.id == "p-steps":
            self._sync_autofudge_steps_visibility()

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        if event.checkbox.id == "p-fracture":
            self._sync_autofudge_fracture_visibility()

    def on_select_changed(self, event: Select.Changed) -> None:
        self.update_envelopes_ui()
        if event.select.id == "p-split_by":
            self._sync_autofudge_fracture_visibility()

    def update_envelopes_ui(self) -> None:
        if not self.active_algo:
            return
        config = ALGORITHMS[self.active_algo]
        for p in config.get("params", []):
            if p["type"] == "envelope":
                p_name = p["name"]
                display_label = p.get("label", p_name.replace("_", " ").title())
                try:
                    shape = self.query_one(f"#p-{p_name}-shape", Select).value
                    val_input = self.query_one(f"#p-{p_name}-value", Input)
                    val_str = val_input.value.strip()
                    graph = self.query_one(f"#p-{p_name}-graph", EnvelopeGraph)
                    invert_btn = self.query_one(f"#p-{p_name}-invert", Button)
                    val_row = self.query_one(f"#row-p-{p_name}-val", Horizontal)

                    shape_str = str(shape)
                    is_flat = shape_str in ("none", "flat", str(Select.BLANK))
                    is_audio = shape_str == "audio_file"

                    # --- Value row: label, placeholder, visibility ---
                    try:
                        lbl = self.query_one(f"#p-{p_name}-label", Label)
                        if is_audio:
                            lbl.update("File:")
                        elif is_flat:
                            lbl.update(f"{display_label}:")
                        else:
                            lbl.update("Scale:")
                    except Exception:
                        pass

                    if is_flat:
                        val_input.placeholder = "value"
                        val_row.remove_class("envelope-hidden")
                    elif is_audio:
                        val_input.placeholder = "path to modulator audio file"
                        val_row.remove_class("envelope-hidden")
                    else:
                        val_input.placeholder = "scale (multiplier)"
                        val_row.remove_class("envelope-hidden")

                    # --- Browse button ---
                    try:
                        browse_btn = self.query_one(f"#p-{p_name}-browse", Button)
                        if is_audio:
                            browse_btn.add_class("envelope-browse-btn-visible")
                        else:
                            browse_btn.remove_class("envelope-browse-btn-visible")
                    except Exception:
                        pass

                    # --- Invert button ---
                    if is_flat:
                        invert_btn.add_class("envelope-hidden")
                    else:
                        invert_btn.remove_class("envelope-hidden")

                    # --- Graph ---
                    if is_flat:
                        graph.add_class("envelope-hidden")
                        graph.raw_curve = None
                    else:
                        graph.remove_class("envelope-hidden")
                        if is_audio:
                            # Try to load the file's amplitude envelope for a live preview.
                            graph.raw_curve = None
                            path_str = val_str
                            if path_str and Path(path_str).is_file():
                                try:
                                    import soundfile as _sf

                                    audio_data, _ = _sf.read(path_str, always_2d=True)
                                    mono = np.abs(audio_data.mean(axis=1))
                                    graph.raw_curve = mono
                                    graph.tooltip = (
                                        f"audio_file preview: {Path(path_str).name}"
                                    )
                                except Exception:
                                    graph.raw_curve = None
                                    graph.tooltip = (
                                        "audio_file: could not read file for preview."
                                    )
                            else:
                                graph.tooltip = (
                                    "audio_file: enter or browse a path to preview."
                                )
                        else:
                            graph.raw_curve = None
                            val = float(val_str) if val_str else 0.0
                            graph.shape_name = shape_str
                            graph.value_val = val
                            graph.tooltip = "Click to maximize/minimize preview"
                        graph.update_graph()

                except Exception:
                    pass


def run_tui():
    app = AudioFudgeTUI()
    app.run()


if __name__ == "__main__":
    run_tui()
