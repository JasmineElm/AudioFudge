# ruff: noqa
"""
Auto-generated __init__.py for dsp_modules.
"""

from .sox_highpass import sox_highpass  # noqa: F401, E402
from .sox_flanger import sox_flanger  # noqa: F401, E402
from .waveshaper import waveshaper  # noqa: F401, E402
from .mammut import mammut  # noqa: F401, E402
from .recombine import recombine  # noqa: F401, E402
from .compand import compand  # noqa: F401, E402
from .clouds_reverb import clouds_reverb  # noqa: F401, E402
from .matrix import matrix_mixer  # noqa: F401, E402
from .sox_speed import sox_speed  # noqa: F401, E402
from .moorer_reverb import moorer_reverb  # noqa: F401, E402
from .decimate import decimate  # noqa: F401, E402
from .sox_equalizer import sox_equalizer  # noqa: F401, E402
from .librosa_mock import stft, istft, librosa_mock_frame, pyin  # noqa: F401, E402
from .sox_biquad import sox_biquad  # noqa: F401, E402
from .ringmod import ringmod  # noqa: F401, E402
from .tape_saturation import tape_saturation  # noqa: F401, E402
from .sox_overdrive import sox_overdrive  # noqa: F401, E402
from .bubbler import bubbler  # noqa: F401, E402
from .resample import resample  # noqa: F401, E402
from .fracture import fracture  # noqa: F401, E402
from .sox_silence import sox_silence  # noqa: F401, E402
from .temporal_gravity_warp import temporal_gravity_warp  # noqa: F401, E402
from .reverse import reverse  # noqa: F401, E402
from .pitchshift import pitchshift  # noqa: F401, E402
from .mammut_multiply import mammut_multiply  # noqa: F401, E402
from .pitch_drift import pitch_drift  # noqa: F401, E402
from .sox_trim import sox_trim  # noqa: F401, E402
from .moog_ladder import moog_ladder  # noqa: F401, E402
from .clouds_corrugator import clouds_corrugator  # noqa: F401, E402
from .image2sound2image import image2sound2image  # noqa: F401, E402
from .sox_hilbert import sox_hilbert  # noqa: F401, E402
from .auto_tune import autotune  # noqa: F401, E402
from .convolve import convolve  # noqa: F401, E402
from .crusher import crusher  # noqa: F401, E402
from .binaural import binaural  # noqa: F401, E402
from .melt_spectrum import melt_spectrum  # noqa: F401, E402
from .mono2stereo import mono2stereo  # noqa: F401, E402
from .io import read_audio, write_audio  # noqa: F401, E402
from .amplitude import amplitude  # noqa: F401, E402
from .sox_treble import sox_treble  # noqa: F401, E402
from .cdp_formants import get_cepstral_envelope, shift_envelope, formants  # noqa: F401, E402
from .feedforward import feedforward_delay  # noqa: F401, E402
from .cdp_combine import combine  # noqa: F401, E402
from .mammut_utils import optimize_windowsize, interpolate_angles, zigzag  # noqa: F401, E402
from .cdp_blur import blur  # noqa: F401, E402
from .envelopes import parse_envelope  # noqa: F401, E402
from .sox_echoes import sox_echoes  # noqa: F401, E402
from .sox_dcshift import sox_dcshift  # noqa: F401, E402
from .sox_bandreject import sox_bandreject  # noqa: F401, E402
from .frequency_splicer import splice_spectrum, create_morphed_signal  # noqa: F401, E402
from .sox_tremolo import sox_tremolo  # noqa: F401, E402
from .pitchdelay import pitch_delay  # noqa: F401, E402
from .cdp_distort import distort  # noqa: F401, E402
from .multiband_distortion import multiband_distortion  # noqa: F401, E402
from .sox_lowpass import sox_lowpass  # noqa: F401, E402
from .sox_bass import sox_bass  # noqa: F401, E402
from .tape_delay import tape_delay  # noqa: F401, E402
from .negative_audio import (
    smooth_signal,
    sidechain_compressor,
    create_negative_waveform,
)  # noqa: F401, E402
from .sox_deemph import sox_deemph  # noqa: F401, E402
from .sox_repeat import sox_repeat  # noqa: F401, E402
from .sox_sinc import sox_sinc  # noqa: F401, E402
from .sox_mcompand import sox_mcompand  # noqa: F401, E402
from .clouds_diffuser import clouds_diffuser  # noqa: F401, E402
from .mutate import mutate  # noqa: F401, E402
from .delay import delay_line  # noqa: F401, E402
from .fdn_reverb import fdn_reverb  # noqa: F401, E402
from .pvoc import phase_vocoder  # noqa: F401, E402
from .topological_dynamics_compressor import topological_compressor  # noqa: F401, E402
from .mammut_combsplit import mammut_combsplit  # noqa: F401, E402
from .sox_phaser import sox_phaser  # noqa: F401, E402
from .chebyshev import hermite_interpolate, chebyshev  # noqa: F401, E402
from .sox_pad import sox_pad  # noqa: F401, E402
from .mammut_split_real_imag import mammut_split_real_imag  # noqa: F401, E402
from .sox_noisered import sox_noisered  # noqa: F401, E402
from .morphfilter import make_morphfilter_windows, morph_filter  # noqa: F401, E402
from .stereo_width import stereo_width  # noqa: F401, E402
from .compressor import compressor  # noqa: F401, E402
from .sox_contrast import sox_contrast  # noqa: F401, E402
from .sox_noiseprof import sox_noiseprof  # noqa: F401, E402
from .sox_chorus import sox_chorus  # noqa: F401, E402
from .windows import bessel_i0, get_window  # noqa: F401, E402
from .sox_bandpass import sox_bandpass  # noqa: F401, E402
from .sitar_sympathetic_resonance import sitar_sympathetic_resonance  # noqa: F401, E402
from .sox_reverb import sox_reverb  # noqa: F401, E402
from .stitch import stitch  # noqa: F401, E402
from .sox_utils import detect_vad_segments  # noqa: F401, E402
from .paulstretch import paulstretch  # noqa: F401, E402
from .sox_echo import sox_echo  # noqa: F401, E402
from .pitch_flutter import flutter  # noqa: F401, E402
from .sox_fade import sox_fade  # noqa: F401, E402
from .glitch import glitch_machine, glitch  # noqa: F401, E402
from .sox_oops import sox_oops  # noqa: F401, E402
from .clouds_beatcutter import clouds_beatcutter  # noqa: F401, E402
from .cdp_texture import texture  # noqa: F401, E402
from .stereo_rotation import stereo_rotation  # noqa: F401, E402
from .sox_riaa import sox_riaa  # noqa: F401, E402
from .variable_quantizer import variable_quantizer  # noqa: F401, E402
from .granular import granular_synth  # noqa: F401, E402
from .fractional_calculus_compressor import (
    generalized_binomial,
    fractional_derivative,
    fractional_compressor,
)  # noqa: F401, E402
from .dynamics import dynamics  # noqa: F401, E402
from .sox_allpass import sox_allpass  # noqa: F401, E402
from .stereo2mono import stereo2mono  # noqa: F401, E402
from .lofi import lofi
from .melt_spectrum import main as melt_spectrum_main
from .spectral_flow_compressor import spectral_flow_compressor
from .spectral_quantization import quantize_spectrum_stft
from .time_slice import main as time_slice_main
from .cdp_extend import cdp_extend
from .cdp_pitch import cdp_pitch
from .cdp_repitch import cdp_repitch
from .cdp_stretch import cdp_stretch
from .cdp_focus import cdp_focus
from .cdp_hilite import cdp_hilite
from .cdp_pvoc import cdp_pvoc
from .cdp_strange import cdp_strange
from .cdp_filter import cdp_filter
from .cdp_morph import cdp_morph
from .freeverb import freeverb
from .cepstral import cepstral_liftering
from .flip_freq import flip_freq
from .log_freq import log_freq
from .smear import smear
from .tarnish import tarnish
from .mindmachine import mindmachine
from .extrapolate import extrapolate
from .shrink import shrink
from .percussion import percussion
from .zoom import zoom
from .contrast import contrast
from .spectral_convolve import spectral_convolve
from .spectral_envelope import spectral_envelope
from .analyze import analyze_audio
from .extract import extract_samples
from .tagging import tag_wav_file, write_wav_metadata
