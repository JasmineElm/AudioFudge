import inspect

import pytest

from audiofudge import dsp_modules

# Dynamically discover all standard DSP functions
STANDARD_FUNCS = []
for name in dir(dsp_modules):
    if not name.startswith("_"):
        obj = getattr(dsp_modules, name)
        if inspect.isfunction(obj):
            sig = inspect.signature(obj)
            params = list(sig.parameters.values())
            if len(params) >= 2:
                p1, p2 = params[0], params[1]
                if p1.name in ("in_path", "input_file", "in_file") and p2.name in (
                    "out_path",
                    "output_file",
                    "out_file",
                ):
                    if (
                        p1.default == inspect.Parameter.empty
                        and p2.default == inspect.Parameter.empty
                    ):
                        rest_have_defaults = all(
                            p.default != inspect.Parameter.empty
                            for p in params[2:]
                            if p.kind
                            not in (
                                inspect.Parameter.VAR_POSITIONAL,
                                inspect.Parameter.VAR_KEYWORD,
                            )
                        )
                        if rest_have_defaults:
                            STANDARD_FUNCS.append(obj)


@pytest.mark.parametrize("dsp_func", STANDARD_FUNCS, ids=lambda f: f.__name__)
def test_dsp_smoke(dsp_func, mock_soundfile, tmp_path):
    """
    Generic smoke test for all standard DSP modules.
    Ensures that calling them with default parameters does not crash,
    and that they eventually call soundfile.write (via our mocked I/O).
    """
    in_path = "fake_input.wav"
    out_path = str(tmp_path / "fake_output.wav")

    if dsp_func.__name__ == "image2sound2image":
        out_path = str(tmp_path / "fake_output.png")

    # We must reset the mock call count for each parameterized run
    mock_soundfile.write.reset_mock()

    # Some modules do complex things, so we wrap the call.
    try:
        dsp_func(in_path, out_path)
    except Exception as e:
        pytest.fail(f"{dsp_func.__name__} failed with {type(e).__name__}: {str(e)}")

    import os

    if dsp_func.__name__ == "image2sound2image":
        assert os.path.exists(out_path), "image2sound2image did not write a PNG file."
    elif dsp_func.__name__ == "paulstretch":
        assert mock_soundfile.write.called, (
            "paulstretch did not write an output file via sf.write."
        )
    else:
        assert mock_soundfile.write.called, (
            f"{dsp_func.__name__} did not write an output file."
        )
