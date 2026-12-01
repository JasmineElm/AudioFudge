"""Pure-Python WAV RIFF ID3v2.4 metadata and 'smpl' loop chunk writer."""

from __future__ import annotations

import shutil
import struct
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import soundfile as sf

from .analyze import analyze_audio


@dataclass(frozen=True)
class AudioMetadata:
    """Metadata fields embedded into output WAV files."""

    album: str
    date: str
    original_quality: str
    source: str
    original_file: str
    bpm: str | None = None
    key: str | None = None
    dsp_chain: str | None = None


def get_file_creation_date(path: Path | str) -> str:
    """Return file creation date (YYYY-MM-DD), falling back to modification time."""
    stat_info = Path(path).stat()
    timestamp = getattr(stat_info, "st_birthtime", None)
    if timestamp is None or timestamp <= 0:
        timestamp = stat_info.st_mtime
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d")


def inspect_original_quality(input_path: Path | str) -> str:
    """Return '<format>,<sample_rate>,<subtype>' for an input audio file."""
    src = Path(input_path)
    info = sf.info(str(src))
    fmt = src.suffix.lstrip(".").lower() or info.format.lower()
    return f"{fmt},{info.samplerate},{info.subtype}"


def build_metadata_from_file(
    input_path: Path | str,
    *,
    album: str | None = None,
    source: str = "file",
    bpm: float | None = None,
    key: str | None = None,
    dsp_chain: str | None = None,
) -> AudioMetadata:
    """Construct AudioMetadata from a source audio file and optional analysis tags."""
    src = Path(input_path).resolve()
    bpm_str = str(int(round(bpm))) if bpm is not None and bpm > 0 else None
    return AudioMetadata(
        album=album if album is not None else src.parent.name,
        date=get_file_creation_date(src),
        original_quality=inspect_original_quality(src),
        source=source,
        original_file=str(src),
        bpm=bpm_str,
        key=key,
        dsp_chain=dsp_chain,
    )


def _encode_syncsafe(value: int) -> bytes:
    """Encode an integer as a 4-byte ID3v2 syncsafe integer."""
    return bytes(
        [
            (value >> 21) & 0x7F,
            (value >> 14) & 0x7F,
            (value >> 7) & 0x7F,
            value & 0x7F,
        ]
    )


def _id3_text_frame(frame_id: bytes, value: str) -> bytes:
    """Encode a UTF-8 ID3v2.4 text frame."""
    payload = b"\x03" + value.encode("utf-8")
    return frame_id + _encode_syncsafe(len(payload)) + b"\x00\x00" + payload


def _id3_txxx_frame(description: str, value: str) -> bytes:
    """Encode a UTF-8 ID3v2.4 user-defined TXXX frame."""
    payload = b"\x03" + description.encode("utf-8") + b"\x00" + value.encode("utf-8")
    return b"TXXX" + _encode_syncsafe(len(payload)) + b"\x00\x00" + payload


def build_id3v24_tag(metadata: AudioMetadata) -> bytes:
    """Serialize AudioMetadata into an ID3v2.4 tag byte payload."""
    frames = [
        _id3_text_frame(b"TALB", metadata.album),
        _id3_text_frame(b"TDRC", metadata.date),
        _id3_txxx_frame("original_quality", metadata.original_quality),
        _id3_txxx_frame("source", metadata.source),
        _id3_txxx_frame("original_file", metadata.original_file),
    ]
    if metadata.bpm:
        frames.append(_id3_text_frame(b"TBPM", metadata.bpm))
    if metadata.key:
        frames.append(_id3_text_frame(b"TKEY", metadata.key))
    if metadata.dsp_chain:
        frames.append(_id3_txxx_frame("dsp_chain", metadata.dsp_chain))
    body = b"".join(frames)
    return b"ID3\x04\x00\x00" + _encode_syncsafe(len(body)) + body


def build_smpl_chunk(num_frames: int, sample_rate: int) -> bytes:
    """Build a 60-byte RIFF 'smpl' chunk with a full-sample forward loop."""
    sample_period = int(round(1_000_000_000 / max(1, sample_rate)))
    end_frame = max(0, num_frames - 1)
    header = struct.pack("<9I", 0, 0, sample_period, 60, 0, 0, 0, 1, 0)
    loop = struct.pack("<6I", 0, 0, 0, end_frame, 0, 0)
    payload = header + loop
    return b"smpl" + struct.pack("<I", len(payload)) + payload


def write_wav_metadata(
    wav_path: Path | str,
    metadata: AudioMetadata,
    *,
    write_smpl: bool = False,
) -> Path:
    """Embed an ID3v2.4 'id3 ' chunk (and optional 'smpl' loop chunk) into a WAV file."""
    target = Path(wav_path)
    raw = target.read_bytes()
    if len(raw) < 12 or raw[:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError(f"Not a valid RIFF WAVE file: {target}")

    sample_rate = 48000
    block_align = 4
    data_size = 0
    out = bytearray(raw[:12])
    pos = 12
    total = len(raw)

    while pos + 8 <= total:
        chunk_id = raw[pos : pos + 4]
        chunk_size = struct.unpack_from("<I", raw, pos + 4)[0]
        padded_end = min(total, pos + 8 + chunk_size + (chunk_size % 2))
        cid_lower = chunk_id.lower()

        if cid_lower == b"fmt " and pos + 22 <= total:
            sample_rate = struct.unpack_from("<I", raw, pos + 12)[0]
            block_align = max(1, struct.unpack_from("<H", raw, pos + 20)[0])
        elif cid_lower == b"data":
            data_size = chunk_size

        drop_chunk = cid_lower == b"id3 " or (write_smpl and cid_lower == b"smpl")
        if not drop_chunk:
            out.extend(raw[pos:padded_end])
        pos = padded_end

    if write_smpl and data_size > 0:
        out.extend(build_smpl_chunk(data_size // block_align, sample_rate))

    id3_bytes = build_id3v24_tag(metadata)
    out.extend(b"id3 ")
    out.extend(struct.pack("<I", len(id3_bytes)))
    out.extend(id3_bytes)
    if len(id3_bytes) % 2:
        out.append(0)

    struct.pack_into("<I", out, 4, len(out) - 8)
    target.write_bytes(out)
    return target


def tag_wav_file(
    source_path: str,
    target_path: str,
    *,
    auto_analyze: bool = True,
    write_smpl: bool = True,
    album: str | None = None,
    source: str = "file",
    bpm: float | None = None,
    key: str | None = None,
    dsp_chain: str | None = None,
) -> Path:
    """Copy a WAV file if needed and embed ID3v2.4 metadata and optional 'smpl' loop chunk."""
    src = Path(source_path)
    dst = Path(target_path)
    if dst.suffix.lower() != ".wav":
        raise ValueError(f"WAV tagging only supports .wav outputs, got: {dst.suffix}")

    dst.resolve().parent.mkdir(parents=True, exist_ok=True)
    if src.resolve() != dst.resolve():
        shutil.copy2(src, dst)

    detected_bpm = bpm
    detected_key = key
    if auto_analyze and (detected_bpm is None or detected_key is None):
        analysis = analyze_audio(src)
        if detected_bpm is None:
            detected_bpm = analysis.bpm
        if detected_key is None:
            detected_key = analysis.musical_key

    metadata = build_metadata_from_file(
        src,
        album=album,
        source=source,
        bpm=detected_bpm,
        key=detected_key,
        dsp_chain=dsp_chain,
    )
    return write_wav_metadata(dst, metadata, write_smpl=write_smpl)
