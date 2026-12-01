"""Batch audio processing with predefined DSP chains or random per-candidate effects."""

from __future__ import annotations

import json
import os
import random
import re
import shutil
import tempfile
import threading
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from audiofudge import dsp_modules as dsp
from audiofudge.autofudge import (
    _ensure_finite_audio,
    get_eligible_algorithms,
    randomize_params,
)
from audiofudge.dsp_modules.analyze import analyze_audio
from audiofudge.dsp_modules.extract import (
    ExtractConfig,
    SampleCandidate,
    analyze_candidates,
    apply_loop_fade_array,
)
from audiofudge.dsp_modules.io import read_audio, write_audio
from audiofudge.dsp_modules.tagging import build_metadata_from_file, write_wav_metadata
from audiofudge.logger import echo
from audiofudge.tui_pages import ALGORITHMS

SUPPORTED_EXTENSIONS = (".wav", ".aif", ".aiff", ".flac", ".ogg")
_UNSAFE_FILENAME_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]+')


@dataclass(frozen=True)
class ChainStep:
    """A single algorithm invocation in a predefined DSP chain."""

    algo_key: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class BatchConfig:
    """Configuration for a batch processing run."""

    output_dir: Path
    recursive: bool = False
    naming_strategy: str = "descriptive"
    output_format: str = "wav"
    group_by: str = "none"
    overwrite: bool = False
    dry_run: bool = False
    workers: int = 0
    max_total_samples: int = 0
    extract_first: bool = False
    extract_config: ExtractConfig = field(default_factory=ExtractConfig)
    tag_outputs: bool = True
    write_smpl: bool = True
    source: str = "file"
    chain: tuple[ChainStep, ...] = ()
    random_mode: bool = False
    steps: int | None = None
    min_fx: int = 1
    max_fx: int = 3
    seed: int | None = None
    allowed_categories: list[str] | None = None


@dataclass(frozen=True)
class BatchFileResult:
    """Outcome of processing a single input file in a batch run."""

    input_path: Path
    status: str
    output_paths: tuple[Path, ...] = ()
    chains_applied: tuple[str, ...] = ()
    error: str | None = None


class _SampleBudget:
    """Thread-safe global cap on total output samples produced in a batch run."""

    def __init__(self, limit: int) -> None:
        self._remaining = limit
        self._lock = threading.Lock()

    def is_exhausted(self) -> bool:
        """Return True when no sample budget remains."""
        with self._lock:
            return self._remaining <= 0

    def try_reserve(self, requested: int) -> int:
        """Reserve up to requested sample slots atomically."""
        if requested <= 0:
            return 0
        with self._lock:
            granted = min(requested, max(0, self._remaining))
            self._remaining -= granted
            return granted

    def release(self, count: int) -> None:
        """Return unused reserved slots to the pool."""
        if count <= 0:
            return
        with self._lock:
            self._remaining += count


def _coerce_param_value(raw: str) -> Any:
    """Coerce a string parameter value into bool, int, float, or str."""
    lowered = raw.strip().lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if lowered == "none":
        return None
    try:
        return int(raw)
    except ValueError:
        pass
    try:
        return float(raw)
    except ValueError:
        return raw.strip()


def _parse_json_chain(path: Path) -> tuple[ChainStep, ...]:
    """Load a predefined DSP chain from a JSON file."""
    raw_items = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_items, list):
        raise ValueError("JSON chain file must contain a list of step objects.")
    steps: list[ChainStep] = []
    for item in raw_items:
        if not isinstance(item, dict) or "algo" not in item:
            raise ValueError(
                "Each JSON chain step must be an object with an 'algo' key."
            )
        params = item.get("params", {})
        if not isinstance(params, dict):
            raise ValueError("Each JSON chain step's 'params' must be an object.")
        steps.append(ChainStep(algo_key=str(item["algo"]).strip(), params=dict(params)))
    return tuple(steps)


def parse_chain_spec(chain_spec: str) -> tuple[ChainStep, ...]:
    """Parse a chain spec string or JSON file path into ChainStep tuples.

    Inline syntax: ``"reverse,pvoc:stretch=1.5;shift=2,amplitude:gain_db=-3"``.
    """
    spec = chain_spec.strip()
    if not spec:
        return ()
    maybe_path = Path(spec)
    if maybe_path.suffix.lower() == ".json" and maybe_path.is_file():
        return _parse_json_chain(maybe_path)

    steps: list[ChainStep] = []
    for token in spec.split(","):
        entry = token.strip()
        if not entry:
            continue
        if ":" not in entry:
            steps.append(ChainStep(algo_key=entry))
            continue
        algo_key, params_str = entry.split(":", 1)
        params: dict[str, Any] = {}
        for pair in params_str.split(";"):
            pair = pair.strip()
            if not pair:
                continue
            if "=" not in pair:
                raise ValueError(f"Invalid parameter '{pair}' in chain step '{entry}'.")
            key, val = pair.split("=", 1)
            params[key.strip()] = _coerce_param_value(val)
        steps.append(ChainStep(algo_key=algo_key.strip(), params=params))
    return tuple(steps)


def sanitize_stem(stem: str) -> str:
    """Sanitize a filename stem by stripping unsafe characters."""
    cleaned = _UNSAFE_FILENAME_RE.sub("_", stem).lstrip("-. ").rstrip(" .")
    return cleaned or "sample"


def format_timestamp(seconds: float) -> str:
    """Format seconds as MM.SS for descriptive output names."""
    total_sec = max(0, int(round(seconds)))
    minutes, secs = divmod(total_sec, 60)
    return f"{minutes:02d}.{secs:02d}"


def _is_within(path: Path, parent: Path) -> bool:
    """Return True if path is located inside parent."""
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def discover_audio_files(
    input_path: Path | str,
    output_dir: Path | str,
    recursive: bool = False,
) -> list[Path]:
    """Discover supported audio files from a file or directory."""
    source = Path(input_path).resolve()
    if not source.exists():
        raise FileNotFoundError(f"Input path does not exist: {input_path}")
    if source.is_file():
        if source.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported audio format '{source.suffix}': {source}")
        return [source]
    if not source.is_dir():
        raise ValueError(f"Input path is neither a file nor a directory: {source}")

    out_resolved = Path(output_dir).resolve()
    entries = source.rglob("*") if recursive else source.iterdir()
    discovered: list[Path] = []
    for entry in sorted(entries):
        if not entry.is_file():
            continue
        resolved = entry.resolve()
        if _is_within(resolved, out_resolved):
            continue
        if resolved.suffix.lower() in SUPPORTED_EXTENSIONS:
            discovered.append(resolved)
    return discovered


class BatchNameGenerator:
    """Thread-safe output path generator supporting descriptive, sequential, and source naming."""

    def __init__(self, config: BatchConfig) -> None:
        self._config = config
        self._next_seq = 1
        self._used: set[Path] = set()
        self._lock = threading.Lock()

    def _build_stem(
        self,
        input_path: Path,
        seq: int,
        candidate: SampleCandidate | None,
        sample_index: int | None,
    ) -> str:
        """Build an output filename stem according to the configured strategy."""
        strategy = self._config.naming_strategy
        if strategy == "sequential":
            return f"{seq:03d}"
        if strategy == "source":
            if candidate is not None and sample_index is not None:
                return sanitize_stem(f"{input_path.stem}_sample_{sample_index:02d}")
            return sanitize_stem(input_path.stem)

        parts = [input_path.parent.name, input_path.stem]
        base = "-".join(p for p in parts if p)
        if candidate is not None and candidate.method not in {"passthrough", "trimmed"}:
            base = f"{base}-{format_timestamp(candidate.start_sec)}-{format_timestamp(candidate.end_sec)}"
        tags: list[str] = []
        if candidate is not None and candidate.bpm is not None:
            tags.append(f"{int(round(candidate.bpm))}bpm")
        if candidate is not None and candidate.key:
            tags.append(candidate.key)
        return sanitize_stem(f"{base}_{'_'.join(tags)}" if tags else base)

    def _resolve_dir(self, input_path: Path, candidate: SampleCandidate | None) -> Path:
        """Resolve output subdirectory based on group_by setting."""
        base_dir = self._config.output_dir
        if self._config.group_by == "type":
            bucket = candidate.clip_type if candidate is not None else "oneshots"
            return base_dir / bucket
        if self._config.group_by == "album":
            return base_dir / sanitize_stem(input_path.parent.name or "album")
        return base_dir

    def next_output_path(
        self,
        input_path: Path,
        candidate: SampleCandidate | None = None,
        sample_index: int | None = None,
    ) -> Path:
        """Generate the next unique output path for a processed sample."""
        with self._lock:
            seq = self._next_seq
            self._next_seq += 1
            stem = self._build_stem(input_path, seq, candidate, sample_index)
            ext = f".{self._config.output_format.lstrip('.')}"
            out_dir = self._resolve_dir(input_path, candidate)
            target = out_dir / f"{stem}{ext}"
            if target.resolve() not in self._used:
                self._used.add(target.resolve())
                return target

            suffix_num = 2
            while True:
                alt = out_dir / f"{stem}-{suffix_num}{ext}"
                if alt.resolve() not in self._used:
                    self._used.add(alt.resolve())
                    return alt
                suffix_num += 1


def _resolve_dsp_callable(algo_key: str) -> Any:
    """Resolve a DSP function from ALGORITHMS registry or audiofudge.dsp_modules."""
    if algo_key in ALGORITHMS:
        func = ALGORITHMS[algo_key]["func"]
        return getattr(dsp, func) if isinstance(func, str) else func
    func = getattr(dsp, algo_key, None)
    if callable(func):
        return func
    raise ValueError(f"Unknown DSP algorithm '{algo_key}' in batch chain.")


def apply_chain_to_file(
    input_path: Path,
    output_path: Path,
    chain: Sequence[ChainStep],
) -> str:
    """Apply a predefined sequence of DSP steps to input_path, writing output_path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not chain:
        shutil.copy2(input_path, output_path)
        return "passthrough"

    with tempfile.TemporaryDirectory(prefix="af_chain_") as tmp_dir:
        current_input = str(input_path)
        applied_names: list[str] = []
        for idx, step in enumerate(chain):
            func = _resolve_dsp_callable(step.algo_key)
            step_out = (
                str(output_path)
                if idx == len(chain) - 1
                else str(Path(tmp_dir) / f"step_{idx:02d}.wav")
            )
            _ensure_finite_audio(current_input)
            func(in_path=current_input, out_path=step_out, **step.params)
            _ensure_finite_audio(step_out)
            current_input = step_out
            applied_names.append(step.algo_key)
        return " -> ".join(applied_names)


def apply_random_to_file(
    input_path: Path,
    output_path: Path,
    *,
    steps: int | None,
    min_fx: int,
    max_fx: int,
    allowed_categories: list[str] | None,
    rng_seed: int | None = None,
) -> str:
    """Apply a randomly chosen DSP chain to a single candidate audio file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if rng_seed is not None:
        random.seed(rng_seed)

    eligible = get_eligible_algorithms(allowed_categories)
    eligible_keys = list(eligible.keys())
    total_steps = random.randint(min_fx, max_fx) if steps is None else steps
    if total_steps <= 0 or not eligible_keys:
        shutil.copy2(input_path, output_path)
        return "passthrough"

    with tempfile.TemporaryDirectory(prefix="af_rand_") as tmp_dir:
        current_input = str(input_path)
        applied_names: list[str] = []
        for idx in range(total_steps):
            algo_key = random.choice(eligible_keys)
            algo_info = eligible[algo_key]
            func = algo_info["func"]
            if isinstance(func, str):
                func = getattr(dsp, func)
            params = randomize_params(algo_key, algo_info.get("params", []))
            step_out = str(Path(tmp_dir) / f"rand_{idx:02d}.wav")
            _ensure_finite_audio(current_input)
            try:
                func(in_path=current_input, out_path=step_out, **params)
                _ensure_finite_audio(step_out)
                current_input = step_out
                applied_names.append(algo_key)
            except (ValueError, RuntimeError, OSError):
                continue

        shutil.copy2(current_input, output_path)
        return " -> ".join(applied_names) if applied_names else "passthrough"


def _prepare_candidate_slices(
    input_path: Path, config: BatchConfig, tmp_dir: Path
) -> list[tuple[Path, SampleCandidate | None]]:
    """Return (source_slice_path, candidate_meta) pairs for an input file."""
    if not config.extract_first:
        return [(input_path, None)]

    data, sample_rate = read_audio(str(input_path))
    mono = np.mean(data, axis=1) if data.shape[1] > 1 else data[:, 0]
    candidates = analyze_candidates(mono, sample_rate, config.extract_config)
    slices: list[tuple[Path, SampleCandidate | None]] = []
    for idx, cand in enumerate(candidates, start=1):
        start_idx = max(0, int(round(cand.start_sec * sample_rate)))
        end_idx = min(data.shape[0], int(round(cand.end_sec * sample_rate)))
        chunk = data[start_idx:end_idx]
        if config.extract_config.ensure_loop and config.extract_config.fade_ms > 0.0:
            chunk = apply_loop_fade_array(
                chunk, sample_rate, config.extract_config.fade_ms
            )
        slice_path = tmp_dir / f"cand_{idx:02d}.wav"
        write_audio(str(slice_path), chunk, sample_rate)
        slices.append((slice_path, cand))
    return slices


def _tag_batch_output(
    output_path: Path,
    original_input: Path,
    candidate: SampleCandidate | None,
    chain_summary: str,
    config: BatchConfig,
) -> None:
    """Optionally embed WAV ID3v2.4 metadata and 'smpl' loop chunk."""
    if not config.tag_outputs or output_path.suffix.lower() != ".wav":
        return
    bpm = candidate.bpm if candidate is not None else None
    key = candidate.key if candidate is not None else None
    if bpm is None and key is None:
        analysis = analyze_audio(output_path)
        bpm, key = analysis.bpm, analysis.musical_key
    meta = build_metadata_from_file(
        original_input,
        source=config.source,
        bpm=bpm,
        key=key,
        dsp_chain=chain_summary,
    )
    write_wav_metadata(output_path, meta, write_smpl=config.write_smpl)


def _render_candidate_slice(
    slice_path: Path,
    target: Path,
    original_input: Path,
    cand: SampleCandidate | None,
    file_index: int,
    cand_idx: int,
    config: BatchConfig,
) -> str:
    """Apply configured chain or random DSP effects to one slice and tag output."""
    if config.dry_run:
        return "dry-run"
    if config.random_mode:
        item_seed = (
            config.seed + file_index * 1000 + cand_idx
            if config.seed is not None
            else None
        )
        summary = apply_random_to_file(
            slice_path,
            target,
            steps=config.steps,
            min_fx=config.min_fx,
            max_fx=config.max_fx,
            allowed_categories=config.allowed_categories,
            rng_seed=item_seed,
        )
    else:
        summary = apply_chain_to_file(slice_path, target, config.chain)
    _tag_batch_output(target, original_input, cand, summary, config)
    return summary


def _process_single_file(
    input_path: Path,
    file_index: int,
    config: BatchConfig,
    namer: BatchNameGenerator,
    budget: _SampleBudget | None,
) -> BatchFileResult:
    """Process one discovered input file (optionally extracting candidates first)."""
    if budget is not None and budget.is_exhausted():
        return BatchFileResult(input_path=input_path, status="skipped")

    reserved = 0
    outputs: list[Path] = []
    chains: list[str] = []
    try:
        with tempfile.TemporaryDirectory(prefix="af_batch_") as tmp_dir:
            slices = _prepare_candidate_slices(input_path, config, Path(tmp_dir))
            if budget is not None:
                reserved = budget.try_reserve(len(slices))
                if reserved <= 0:
                    return BatchFileResult(input_path=input_path, status="skipped")
                slices = slices[:reserved]

            for cand_idx, (slice_path, cand) in enumerate(slices, start=1):
                target = namer.next_output_path(
                    input_path, candidate=cand, sample_index=cand_idx
                )
                if not config.overwrite and target.exists():
                    continue
                summary = _render_candidate_slice(
                    slice_path, target, input_path, cand, file_index, cand_idx, config
                )
                outputs.append(target)
                chains.append(summary)
    except (ValueError, RuntimeError, OSError) as exc:
        return BatchFileResult(input_path=input_path, status="failed", error=str(exc))
    finally:
        if budget is not None and reserved > len(outputs):
            budget.release(reserved - len(outputs))

    if not outputs:
        return BatchFileResult(input_path=input_path, status="skipped")
    return BatchFileResult(
        input_path=input_path,
        status="dry-run" if config.dry_run else "processed",
        output_paths=tuple(outputs),
        chains_applied=tuple(chains),
    )


def _resolve_worker_count(requested: int, file_count: int) -> int:
    """Resolve effective parallel worker count."""
    if requested > 0:
        return min(requested, max(1, file_count))
    cpu_count = os.cpu_count() or 4
    return min(cpu_count, max(1, file_count))


def _run_parallel_batch(
    files: Sequence[Path],
    config: BatchConfig,
    namer: BatchNameGenerator,
    budget: _SampleBudget | None,
    worker_count: int,
) -> list[BatchFileResult]:
    """Execute batch file processing using a bounded ThreadPoolExecutor."""
    indexed_results: dict[int, BatchFileResult] = {}
    in_flight: dict[Future[BatchFileResult], int] = {}
    file_iter = iter(enumerate(files))
    exhausted = False

    with ThreadPoolExecutor(max_workers=worker_count) as executor:
        while True:
            while (
                not exhausted
                and len(in_flight) < worker_count
                and (budget is None or not budget.is_exhausted())
            ):
                try:
                    idx, file_path = next(file_iter)
                except StopIteration:
                    exhausted = True
                    break
                fut = executor.submit(
                    _process_single_file, file_path, idx, config, namer, budget
                )
                in_flight[fut] = idx

            if not in_flight:
                break
            done, _ = wait(in_flight.keys(), return_when=FIRST_COMPLETED)
            for fut in done:
                idx = in_flight.pop(fut)
                res = fut.result()
                echo(
                    f"[{res.status}] {res.input_path.name} -> {len(res.output_paths)} file(s)"
                )
                indexed_results[idx] = res

    return [indexed_results[i] for i in sorted(indexed_results)]


def run_batch(input_path: Path | str, config: BatchConfig) -> list[BatchFileResult]:
    """Discover inputs and run batch processing across all candidate files."""
    if config.chain and config.random_mode:
        raise ValueError("Cannot specify both a predefined chain and random mode.")
    if config.min_fx > config.max_fx:
        raise ValueError("min_fx cannot be greater than max_fx.")

    files = discover_audio_files(
        input_path, config.output_dir, recursive=config.recursive
    )
    if not files:
        return []
    if not config.dry_run:
        config.output_dir.mkdir(parents=True, exist_ok=True)

    namer = BatchNameGenerator(config)
    budget = (
        _SampleBudget(config.max_total_samples)
        if config.max_total_samples > 0
        else None
    )
    worker_count = _resolve_worker_count(config.workers, len(files))

    if worker_count <= 1 or (config.random_mode and config.seed is not None):
        results: list[BatchFileResult] = []
        for idx, file_path in enumerate(files):
            if budget is not None and budget.is_exhausted():
                break
            res = _process_single_file(file_path, idx, config, namer, budget)
            echo(f"[{res.status}] {file_path.name} -> {len(res.output_paths)} file(s)")
            results.append(res)
        return results

    return _run_parallel_batch(files, config, namer, budget, worker_count)
