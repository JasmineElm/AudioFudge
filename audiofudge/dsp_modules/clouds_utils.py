"""DSP module for Clouds Utils."""

import numpy as np


class ReverbDelayLine:
    def __init__(self, size):
        self.buffer = np.zeros(size, dtype=np.float32)
        self.write_ptr = 0
        self.size = size

    def write(self, val):
        self.buffer[self.write_ptr] = val
        self.write_ptr = (self.write_ptr + 1) % self.size

    def read_tap(self, tap):
        idx = (self.write_ptr - 1 - tap) % self.size
        return self.buffer[idx]

    def read_interpolate(self, tap_float):
        idx_lower = int(np.floor(tap_float))
        idx_upper = (idx_lower + 1) % self.size
        frac = tap_float - idx_lower

        lower_ptr = (self.write_ptr - 1 - idx_lower) % self.size
        upper_ptr = (self.write_ptr - 1 - idx_upper) % self.size

        return (1.0 - frac) * self.buffer[lower_ptr] + frac * self.buffer[upper_ptr]
