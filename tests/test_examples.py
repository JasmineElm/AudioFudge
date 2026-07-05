import os
import re
import shlex
import subprocess

import numpy as np
import pytest
import soundfile as sf

DOC_PATH = os.path.join(os.path.dirname(__file__), "..", "docs", "functions.md")


def extract_examples():
    if not os.path.exists(DOC_PATH):
        return []

    with open(DOC_PATH, "r") as f:
        content = f.read()

    examples = []
    blocks = re.findall(r"[ \t]*```bash\n(.*?)\n[ \t]*```", content, re.DOTALL)
    for block in blocks:
        for line in block.split("\n"):
            line = line.strip()
            if line.startswith("af ") and not line.startswith("#"):
                # Clean up any trailing comments like `# some comment`
                line = re.sub(r"\s+#.*$", "", line)
                line = line.replace("[options]", "").strip()
                examples.append(line)
    return examples


EXAMPLES = extract_examples()


@pytest.fixture(scope="session")
def input_wav(tmp_path_factory):
    # Create a 0.5s white noise audio file
    fn = tmp_path_factory.mktemp("data") / "input.wav"
    sr = 44100
    noise = np.random.uniform(-1.0, 1.0, sr // 2).astype(np.float32)
    sf.write(str(fn), noise, sr)
    return str(fn)


@pytest.mark.parametrize("command", EXAMPLES)
def test_example_usage(command, input_wav, tmp_path):
    cmd_parts = shlex.split(command)

    new_cmd = []
    for part in cmd_parts:
        if part == "af":
            new_cmd.append("./venv/bin/af")
        elif (
            part.endswith(".wav")
            or part.endswith(".aif")
            or part.endswith(".flac")
            or part.endswith(".txt")
            or part.endswith(".png")
        ):
            filepath = tmp_path / os.path.basename(part)
            # Create a valid file for all positional arguments to satisfy input requirements
            if not filepath.exists():
                if part.endswith(".txt"):
                    filepath.write_text("0.0 0.0\n")
                elif part.endswith(".png"):
                    from PIL import Image

                    img = Image.new("RGB", (10, 10), color="black")
                    img.save(filepath)
                else:
                    import shutil

                    shutil.copy(input_wav, filepath)
            new_cmd.append(str(filepath))
        elif "audio_file" in part and ".wav" in part:
            # Replaces the internal path string with input_wav
            # e.g., audio_file:/path/to/lfo.wav:4000.0 -> audio_file:/.../input.wav:4000.0
            import re

            replaced = re.sub(r"(/.*\.wav)", input_wav, part)
            new_cmd.append(replaced)
        else:
            new_cmd.append(part)

    result = subprocess.run(
        new_cmd,
        capture_output=True,
        text=True,
        cwd=os.path.join(os.path.dirname(__file__), ".."),
    )

    assert result.returncode == 0, (
        f"Command failed: {' '.join(new_cmd)}\nStdout: {result.stdout}\nStderr: {result.stderr}"
    )
