import os
import tempfile
import time

import numpy as np

from audiofudge import dsp_modules as dsp
from audiofudge.autofudge import get_eligible_algorithms


def test_algorithm_speed():
    """
    Test script which captures the speed of each algorithm based on a 1 second white noise audio input.
    Outputs the result to stdout and to speed_benchmark.log in the tests directory.
    """
    sr = 44100
    # 1 second of white noise
    noise = np.random.uniform(-1.0, 1.0, sr).astype(np.float64)

    with tempfile.TemporaryDirectory() as tmpdir:
        in_path = os.path.join(tmpdir, "in_noise.wav")
        dsp.write_audio(in_path, noise, sr)

        algos = get_eligible_algorithms()

        results = []

        for algo_key, info in algos.items():
            func = getattr(dsp, algo_key, None)
            if not func:
                continue

            out_path = os.path.join(tmpdir, f"out_{algo_key}.wav")
            kwargs = {"in_path": in_path, "out_path": out_path}

            # Fill default params
            for p in info.get("params", []):
                if p["type"] != "file":
                    kwargs[p["name"]] = p["default"]

            # Time the execution
            start = time.time()
            try:
                func(**kwargs)
                elapsed = time.time() - start
                results.append((algo_key, elapsed))
            except Exception as e:
                print(f"{algo_key:<30} FAILED: {e}")

        # Sort results by execution time (fastest to slowest)
        results.sort(key=lambda x: x[1])

        print("\n\n=== Algorithm Speed Benchmark (1s White Noise) ===")
        for algo_key, elapsed in results:
            print(f"{algo_key:<30} {elapsed:.4f}s")

        # Write results to a log file
        log_path = os.path.join(os.path.dirname(__file__), "speed_benchmark.log")
        with open(log_path, "w") as f:
            f.write("=== Algorithm Speed Benchmark (1s White Noise) ===\n")
            for algo_key, elapsed in results:
                f.write(f"{algo_key:<30} {elapsed:.4f}s\n")

        assert len(results) > 0, "No algorithms were successfully benchmarked."
