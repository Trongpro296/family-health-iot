"""Frozen PPG detector for offline comparison and explicit adaptive acquisitions.

Protocol elgendi-comparison-v1 uses NeuroKit2 0.3.0's published Elgendi method.
No SpO2 calculation/calibration and no firmware, raw, or database modifications.
"""
import importlib.metadata
import math

import numpy as np

PROTOCOL = "elgendi-comparison-v1"
REFERENCE_VERSION = "0.3.0"
PARAMETERS = {"peakwindow": .111, "beatwindow": .667,
              "beatoffset": .02, "mindelay": .3}
MIN_SECONDS = 8
EDGE_SECONDS = .75
MIN_PEAKS = 5
MAX_IBI_CV = .25
MIN_AUTOCORRELATION = .5


def _load_reference():
    if importlib.metadata.version("neurokit2") != REFERENCE_VERSION:
        raise RuntimeError("Install requirements-analysis.txt for the pinned reference version")
    import neurokit2
    return neurokit2


def _invalid_channel(reason):
    return {"accepted": False, "bpm_candidate": None, "reasons": [reason],
            "candidates": [], "selected_peaks": []}


def _check_raw(values, fs):
    if not np.isfinite(values).all():
        return "nonfinite_samples"
    if np.any(values <= 0) or np.any(values >= 262143):
        return "adc_clipping"
    if np.std(values) < 1:
        return "flat_signal"
    changes = np.r_[0, np.flatnonzero(np.diff(values) != 0) + 1, len(values)]
    if np.max(np.diff(changes)) >= math.ceil(.2*fs):
        return "sustained_plateau"
    return None


def _analyze_channel(values, fs, reference):
    reason = _check_raw(values, fs)
    if reason:
        return _invalid_channel(reason)
    cleaned = np.asarray(reference.ppg_clean(values.copy(), sampling_rate=fs,
                                            method="elgendi"), dtype=float)
    trim = int(round(EDGE_SECONDS*fs))
    interior = cleaned[trim:-trim]
    dc = float(np.mean(values))
    if not np.isfinite(cleaned).all() or np.std(interior)/dc < .0001:
        return _invalid_channel("weak_filtered_signal")
    candidates = []
    for polarity in (1, -1):
        peaks = np.asarray(reference.ppg_findpeaks(
            polarity*cleaned, sampling_rate=fs, method="elgendi",
            **PARAMETERS)["PPG_Peaks"], dtype=int)
        peaks = peaks[(peaks >= trim) & (peaks < len(values)-trim)]
        candidate = {"polarity": polarity, "peak_count": int(len(peaks)),
                     "peaks": peaks.tolist(), "accepted": False, "reasons": []}
        if len(peaks) < MIN_PEAKS:
            candidate["reasons"].append("too_few_peaks")
            candidates.append(candidate)
            continue
        ibi = np.diff(peaks)/fs
        bpm = float(60/np.median(ibi))
        cv = float(np.std(ibi)/np.mean(ibi))
        lag = int(round(fs*60/bpm))
        periodicity = float(np.dot(interior[lag:], interior[:-lag]) /
                            max(np.linalg.norm(interior[lag:]) *
                                np.linalg.norm(interior[:-lag]), 1e-12))
        candidate.update(bpm_candidate=bpm, ibi_cv=cv,
                         autocorrelation_at_peak_period=periodicity)
        if not 30 <= bpm <= 200:
            candidate["reasons"].append("outside_reference_rate_range")
        if cv > MAX_IBI_CV:
            candidate["reasons"].append("irregular_peak_intervals")
        if periodicity < MIN_AUTOCORRELATION:
            candidate["reasons"].append("weak_periodicity_at_peak_period")
        candidate["accepted"] = not candidate["reasons"]
        candidates.append(candidate)
    accepted = [c for c in candidates if c["accepted"]]
    if not accepted:
        result = _invalid_channel("no_candidate_passes_fixed_checks")
        result["candidates"] = candidates
        return result
    rates = [c["bpm_candidate"] for c in accepted]
    if max(rates)-min(rates) > max(5., .1*float(np.median(rates))):
        result = _invalid_channel("polarity_ambiguity")
        result["candidates"] = candidates
        return result
    chosen = min(accepted, key=lambda c: (c["ibi_cv"],
                                         -c["autocorrelation_at_peak_period"]))
    return {"accepted": True, "bpm_candidate": chosen["bpm_candidate"],
            "reasons": [], "candidates": candidates,
            "selected_peaks": chosen["peaks"], "selected_polarity": chosen["polarity"]}


def compare_reference(samples, info):
    """Return technical candidates separately from current production analysis.

    There is no clinical acceptance flag. RED failure need not suppress an IR
    pulse candidate; disagreement between two accepted channels does reject it.
    """
    result = {"protocol": PROTOCOL, "reference_package": "neurokit2",
              "reference_version": REFERENCE_VERSION,
              "method": "Elgendi 2013 / NeuroKit2",
              "parameters": dict(PARAMETERS),
              "gates": {"minimum_seconds": MIN_SECONDS, "edge_seconds": EDGE_SECONDS,
                        "minimum_peaks": MIN_PEAKS, "maximum_ibi_cv": MAX_IBI_CV,
                        "minimum_autocorrelation_at_peak_period": MIN_AUTOCORRELATION},
              "bpm_candidate": None, "technical_accepted": False,
              "clinical_validated": False, "spo2": None,
              "spo2_status": "not_estimated_by_reference_method",
              "reasons": [], "channels": {}}
    fs = float(info.get("rate", 0))
    if not info.get("complete"):
        result["reasons"].append("incomplete_session")
    elif not math.isfinite(fs) or not 20 <= fs <= 3200:
        result["reasons"].append("unsupported_sample_rate")
    elif len(samples) < math.ceil(MIN_SECONDS*fs):
        result["reasons"].append("insufficient_duration")
    elif not np.all(np.diff(samples["index"].to_numpy(dtype=float)) == 1) or samples["segment"].nunique() != 1:
        result["reasons"].append("noncontiguous_samples")
    if result["reasons"]:
        return result
    reference = _load_reference()
    for channel in ("ir", "red"):
        result["channels"][channel] = _analyze_channel(
            samples[channel].to_numpy(dtype=float, copy=True), fs, reference)
    ir, red = result["channels"]["ir"], result["channels"]["red"]
    if not ir["accepted"]:
        result["reasons"].append("ir_reference_rejected")
    elif red["accepted"] and abs(ir["bpm_candidate"]-red["bpm_candidate"]) > max(5., .1*ir["bpm_candidate"]):
        result["reasons"].append("red_ir_rate_disagreement")
    else:
        result["technical_accepted"] = True
        result["bpm_candidate"] = ir["bpm_candidate"]
        if not red["accepted"]:
            result["reasons"].append("pulse_candidate_from_ir_only")
    return result
