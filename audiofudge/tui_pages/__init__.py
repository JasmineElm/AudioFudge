# ruff: noqa: E402

from typing import Any, Dict

ALGORITHMS: Dict[str, Any] = {}

from .amplitude import CONFIG as amplitude_config  # noqa: E402
from .autofudge import CONFIG as autofudge_config  # noqa: E402
from .binaural import CONFIG as binaural_config  # noqa: E402
from .bubbler import CONFIG as bubbler_config  # noqa: E402
from .cdp_blur import CONFIG as cdp_blur_config  # noqa: E402
from .cdp_combine import CONFIG as cdp_combine_config  # noqa: E402
from .cdp_distort import CONFIG as cdp_distort_config  # noqa: E402
from .cdp_formants import CONFIG as cdp_formants_config  # noqa: E402
from .cdp_texture import CONFIG as cdp_texture_config  # noqa: E402
from .chebyshev import CONFIG as chebyshev_config  # noqa: E402
from .clouds_beatcutter import CONFIG as clouds_beatcutter_config  # noqa: E402
from .clouds_corrugator import CONFIG as clouds_corrugator_config  # noqa: E402
from .clouds_diffuser import CONFIG as clouds_diffuser_config  # noqa: E402
from .clouds_reverb import CONFIG as clouds_reverb_config  # noqa: E402
from .compand import CONFIG as compand_config  # noqa: E402
from .compressor import CONFIG as compressor_config  # noqa: E402
from .convolve import CONFIG as convolve_config  # noqa: E402
from .decimate import CONFIG as decimate_config  # noqa: E402
from .delay import CONFIG as delay_config  # noqa: E402
from .dynamics import CONFIG as dynamics_config  # noqa: E402
from .fdn_reverb import CONFIG as fdn_reverb_config  # noqa: E402
from .feedforward import CONFIG as feedforward_config  # noqa: E402
from .fracture import CONFIG as fracture_config  # noqa: E402
from .granular import CONFIG as granular_config  # noqa: E402
from .image2sound2image import CONFIG as image2sound2image_config  # noqa: E402
from .mammut import CONFIG as mammut_config  # noqa: E402
from .mammut_combsplit import CONFIG as mammut_combsplit_config  # noqa: E402
from .mammut_multiply import CONFIG as mammut_multiply_config  # noqa: E402
from .mammut_split_real_imag import (
    CONFIG as mammut_split_real_imag_config,  # noqa: E402
)
from .matrix import CONFIG as matrix_config  # noqa: E402
from .mono2stereo import CONFIG as mono2stereo_config  # noqa: E402
from .moog_ladder import CONFIG as moog_ladder_config  # noqa: E402
from .moorer_reverb import CONFIG as moorer_reverb_config  # noqa: E402
from .morphfilter import CONFIG as morphfilter_config  # noqa: E402
from .multiband_distortion import CONFIG as multiband_distortion_config  # noqa: E402
from .mutate import CONFIG as mutate_config  # noqa: E402
from .paulstretch import CONFIG as paulstretch_config  # noqa: E402
from .pitchdelay import CONFIG as pitchdelay_config  # noqa: E402
from .pitchshift import CONFIG as pitchshift_config  # noqa: E402
from .pvoc import CONFIG as pvoc_config  # noqa: E402
from .recombine import CONFIG as recombine_config  # noqa: E402
from .resample import CONFIG as resample_config  # noqa: E402
from .reverse import CONFIG as reverse_config  # noqa: E402
from .ringmod import CONFIG as ringmod_config  # noqa: E402
from .sox_allpass import CONFIG as sox_allpass_config  # noqa: E402
from .sox_bandpass import CONFIG as sox_bandpass_config  # noqa: E402
from .sox_bandreject import CONFIG as sox_bandreject_config  # noqa: E402
from .sox_bass import CONFIG as sox_bass_config  # noqa: E402
from .sox_biquad import CONFIG as sox_biquad_config  # noqa: E402
from .sox_chorus import CONFIG as sox_chorus_config  # noqa: E402
from .sox_contrast import CONFIG as sox_contrast_config  # noqa: E402
from .sox_dcshift import CONFIG as sox_dcshift_config  # noqa: E402
from .sox_deemph import CONFIG as sox_deemph_config  # noqa: E402
from .sox_echo import CONFIG as sox_echo_config  # noqa: E402
from .sox_echoes import CONFIG as sox_echoes_config  # noqa: E402
from .sox_equalizer import CONFIG as sox_equalizer_config  # noqa: E402
from .sox_fade import CONFIG as sox_fade_config  # noqa: E402
from .sox_flanger import CONFIG as sox_flanger_config  # noqa: E402
from .sox_highpass import CONFIG as sox_highpass_config  # noqa: E402
from .sox_hilbert import CONFIG as sox_hilbert_config  # noqa: E402
from .sox_lowpass import CONFIG as sox_lowpass_config  # noqa: E402
from .sox_mcompand import CONFIG as sox_mcompand_config  # noqa: E402
from .sox_noiseprof import CONFIG as sox_noiseprof_config  # noqa: E402
from .sox_noisered import CONFIG as sox_noisered_config  # noqa: E402
from .sox_oops import CONFIG as sox_oops_config  # noqa: E402
from .sox_overdrive import CONFIG as sox_overdrive_config  # noqa: E402
from .sox_pad import CONFIG as sox_pad_config  # noqa: E402
from .sox_phaser import CONFIG as sox_phaser_config  # noqa: E402
from .sox_repeat import CONFIG as sox_repeat_config  # noqa: E402
from .sox_reverb import CONFIG as sox_reverb_config  # noqa: E402
from .sox_riaa import CONFIG as sox_riaa_config  # noqa: E402
from .sox_silence import CONFIG as sox_silence_config  # noqa: E402
from .sox_sinc import CONFIG as sox_sinc_config  # noqa: E402
from .sox_speed import CONFIG as sox_speed_config  # noqa: E402
from .sox_treble import CONFIG as sox_treble_config  # noqa: E402
from .sox_tremolo import CONFIG as sox_tremolo_config  # noqa: E402
from .sox_trim import CONFIG as sox_trim_config  # noqa: E402
from .stereo2mono import CONFIG as stereo2mono_config  # noqa: E402
from .stereo_width import CONFIG as stereo_width_config  # noqa: E402
from .stitch import CONFIG as stitch_config  # noqa: E402
from .tape_delay import CONFIG as tape_delay_config  # noqa: E402
from .waveshaper import CONFIG as waveshaper_config  # noqa: E402

ALGORITHMS["pvoc"] = pvoc_config
ALGORITHMS["binaural"] = binaural_config
ALGORITHMS["convolve"] = convolve_config
ALGORITHMS["mutate"] = mutate_config
ALGORITHMS["ringmod"] = ringmod_config
ALGORITHMS["dynamics"] = dynamics_config
ALGORITHMS["paulstretch"] = paulstretch_config
ALGORITHMS["chebyshev"] = chebyshev_config
ALGORITHMS["waveshaper"] = waveshaper_config
ALGORITHMS["decimate"] = decimate_config
ALGORITHMS["matrix"] = matrix_config
ALGORITHMS["delay"] = delay_config
ALGORITHMS["pitchdelay"] = pitchdelay_config
ALGORITHMS["bubbler"] = bubbler_config
ALGORITHMS["morphfilter"] = morphfilter_config
ALGORITHMS["compand"] = compand_config
ALGORITHMS["cdp_distort"] = cdp_distort_config
ALGORITHMS["cdp_blur"] = cdp_blur_config
ALGORITHMS["cdp_formants"] = cdp_formants_config
ALGORITHMS["cdp_combine"] = cdp_combine_config
ALGORITHMS["cdp_texture"] = cdp_texture_config
ALGORITHMS["mammut"] = mammut_config
ALGORITHMS["mammut_combsplit"] = mammut_combsplit_config
ALGORITHMS["mammut_split_real_imag"] = mammut_split_real_imag_config
ALGORITHMS["mammut_multiply"] = mammut_multiply_config
ALGORITHMS["image2sound2image"] = image2sound2image_config
ALGORITHMS["resample"] = resample_config
ALGORITHMS["reverse"] = reverse_config
ALGORITHMS["mono2stereo"] = mono2stereo_config
ALGORITHMS["stereo2mono"] = stereo2mono_config
ALGORITHMS["stereo_width"] = stereo_width_config
ALGORITHMS["pitchshift"] = pitchshift_config
ALGORITHMS["recombine"] = recombine_config
ALGORITHMS["stitch"] = stitch_config
ALGORITHMS["fracture"] = fracture_config
ALGORITHMS["amplitude"] = amplitude_config
ALGORITHMS["sox_lowpass"] = sox_lowpass_config
ALGORITHMS["sox_highpass"] = sox_highpass_config
ALGORITHMS["sox_equalizer"] = sox_equalizer_config
ALGORITHMS["sox_tremolo"] = sox_tremolo_config
ALGORITHMS["sox_overdrive"] = sox_overdrive_config
ALGORITHMS["sox_echo"] = sox_echo_config
ALGORITHMS["sox_reverb"] = sox_reverb_config
ALGORITHMS["sox_flanger"] = sox_flanger_config
ALGORITHMS["sox_chorus"] = sox_chorus_config
ALGORITHMS["sox_phaser"] = sox_phaser_config
ALGORITHMS["sox_allpass"] = sox_allpass_config
ALGORITHMS["sox_bandpass"] = sox_bandpass_config
ALGORITHMS["sox_bandreject"] = sox_bandreject_config
ALGORITHMS["sox_bass"] = sox_bass_config
ALGORITHMS["sox_treble"] = sox_treble_config
ALGORITHMS["sox_biquad"] = sox_biquad_config
ALGORITHMS["sox_deemph"] = sox_deemph_config
ALGORITHMS["sox_riaa"] = sox_riaa_config
ALGORITHMS["sox_dcshift"] = sox_dcshift_config
ALGORITHMS["sox_contrast"] = sox_contrast_config
ALGORITHMS["sox_hilbert"] = sox_hilbert_config
ALGORITHMS["sox_echoes"] = sox_echoes_config
ALGORITHMS["sox_mcompand"] = sox_mcompand_config
ALGORITHMS["sox_noiseprof"] = sox_noiseprof_config
ALGORITHMS["sox_noisered"] = sox_noisered_config
ALGORITHMS["sox_pad"] = sox_pad_config
ALGORITHMS["sox_repeat"] = sox_repeat_config
ALGORITHMS["sox_fade"] = sox_fade_config
ALGORITHMS["sox_silence"] = sox_silence_config
ALGORITHMS["sox_trim"] = sox_trim_config
ALGORITHMS["sox_oops"] = sox_oops_config
ALGORITHMS["sox_speed"] = sox_speed_config
ALGORITHMS["sox_sinc"] = sox_sinc_config
ALGORITHMS["moog_ladder"] = moog_ladder_config
ALGORITHMS["moorer_reverb"] = moorer_reverb_config
ALGORITHMS["fdn_reverb"] = fdn_reverb_config
ALGORITHMS["feedforward"] = feedforward_config
ALGORITHMS["tape_delay"] = tape_delay_config
ALGORITHMS["compressor"] = compressor_config
ALGORITHMS["multiband_distortion"] = multiband_distortion_config
ALGORITHMS["granular"] = granular_config
ALGORITHMS["autofudge"] = autofudge_config
ALGORITHMS["clouds_reverb"] = clouds_reverb_config
ALGORITHMS["clouds_beatcutter"] = clouds_beatcutter_config
ALGORITHMS["clouds_diffuser"] = clouds_diffuser_config
ALGORITHMS["clouds_corrugator"] = clouds_corrugator_config

from .auto_tune import CONFIG as auto_tune_config  # noqa: E402
from .fractional_calculus_compressor import (
    CONFIG as fractional_calculus_compressor_config,
)  # noqa: E402
from .frequency_splicer import CONFIG as frequency_splicer_config  # noqa: E402
from .glitch import CONFIG as glitch_config  # noqa: E402
from .lofi import CONFIG as lofi_config  # noqa: E402
from .melt_spectrum import CONFIG as melt_spectrum_config  # noqa: E402
from .negative_audio import CONFIG as negative_audio_config  # noqa: E402
from .pitch_drift import CONFIG as pitch_drift_config  # noqa: E402
from .pitch_flutter import CONFIG as pitch_flutter_config  # noqa: E402
from .sitar_sympathetic_resonance import (
    CONFIG as sitar_sympathetic_resonance_config,  # noqa: E402
)
from .spectral_flow_compressor import (
    CONFIG as spectral_flow_compressor_config,  # noqa: E402
)
from .spectral_quantization import CONFIG as spectral_quantization_config  # noqa: E402
from .tape_saturation import CONFIG as tape_saturation_config  # noqa: E402
from .temporal_gravity_warp import CONFIG as temporal_gravity_warp_config  # noqa: E402
from .time_slice import CONFIG as time_slice_config  # noqa: E402
from .topological_dynamics_compressor import (
    CONFIG as topological_dynamics_compressor_config,
)  # noqa: E402
from .variable_quantizer import CONFIG as variable_quantizer_config  # noqa: E402

ALGORITHMS["auto_tune"] = auto_tune_config
ALGORITHMS["fractional_calculus_compressor"] = fractional_calculus_compressor_config
ALGORITHMS["frequency_splicer"] = frequency_splicer_config
ALGORITHMS["glitch"] = glitch_config
ALGORITHMS["lofi"] = lofi_config
ALGORITHMS["melt_spectrum"] = melt_spectrum_config
ALGORITHMS["negative_audio"] = negative_audio_config
ALGORITHMS["pitch_drift"] = pitch_drift_config
ALGORITHMS["pitch_flutter"] = pitch_flutter_config
ALGORITHMS["sitar_sympathetic_resonance"] = sitar_sympathetic_resonance_config
ALGORITHMS["spectral_flow_compressor"] = spectral_flow_compressor_config
ALGORITHMS["spectral_quantization"] = spectral_quantization_config
ALGORITHMS["tape_saturation"] = tape_saturation_config
ALGORITHMS["temporal_gravity_warp"] = temporal_gravity_warp_config
ALGORITHMS["time_slice"] = time_slice_config
ALGORITHMS["topological_dynamics_compressor"] = topological_dynamics_compressor_config
ALGORITHMS["variable_quantizer"] = variable_quantizer_config
from .crusher import CONFIG as crusher_config  # noqa: E402

ALGORITHMS["crusher"] = crusher_config

from .stereo_rotation import CONFIG as stereo_rotation_config

ALGORITHMS["stereo_rotation"] = stereo_rotation_config

from .cdp_extend import CONFIG as cdp_extend
from .cdp_pitch import CONFIG as cdp_pitch
from .cdp_repitch import CONFIG as cdp_repitch
from .cdp_stretch import CONFIG as cdp_stretch

ALGORITHMS["cdp_extend"] = cdp_extend
ALGORITHMS["cdp_pitch"] = cdp_pitch
ALGORITHMS["cdp_repitch"] = cdp_repitch
ALGORITHMS["cdp_stretch"] = cdp_stretch
from .cdp_focus import CONFIG as cdp_focus
from .cdp_hilite import CONFIG as cdp_hilite
from .cdp_pvoc import CONFIG as cdp_pvoc
from .cdp_strange import CONFIG as cdp_strange

ALGORITHMS["cdp_focus"] = cdp_focus
ALGORITHMS["cdp_hilite"] = cdp_hilite
ALGORITHMS["cdp_pvoc"] = cdp_pvoc
ALGORITHMS["cdp_strange"] = cdp_strange

from .cdp_filter import CONFIG as cdp_filter
from .cdp_morph import CONFIG as cdp_morph

ALGORITHMS["cdp_filter"] = cdp_filter
ALGORITHMS["cdp_morph"] = cdp_morph

from .freeverb import CONFIG as freeverb_config

ALGORITHMS["freeverb"] = freeverb_config

from .cepstral import CONFIG as cepstral_config

ALGORITHMS["cepstral"] = cepstral_config

from .flip_freq import CONFIG as flip_freq_config

ALGORITHMS["flip_freq"] = flip_freq_config

from .log_freq import CONFIG as log_freq_config

ALGORITHMS["log_freq"] = log_freq_config

from .smear import CONFIG as smear_config
ALGORITHMS["smear"] = smear_config

from .tarnish import CONFIG as tarnish_config
ALGORITHMS["tarnish"] = tarnish_config

from .mindmachine import CONFIG as mindmachine_config
ALGORITHMS["mindmachine"] = mindmachine_config

from .extrapolate import CONFIG as extrapolate_config
ALGORITHMS["extrapolate"] = extrapolate_config

from .shrink import CONFIG as shrink_config
ALGORITHMS["shrink"] = shrink_config

from .percussion import CONFIG as percussion_config
ALGORITHMS["percussion"] = percussion_config

from .zoom import CONFIG as zoom_config
ALGORITHMS["zoom"] = zoom_config

from .contrast import CONFIG as contrast_config
ALGORITHMS["contrast"] = contrast_config

from .spectral_convolve import CONFIG as spectral_convolve_config
ALGORITHMS["spectral_convolve"] = spectral_convolve_config

from .spectral_envelope import CONFIG as spectral_envelope_config
ALGORITHMS["spectral_envelope"] = spectral_envelope_config

from .mono2stereo import CONFIG as mono2stereo_config
ALGORITHMS["mono2stereo"] = mono2stereo_config
