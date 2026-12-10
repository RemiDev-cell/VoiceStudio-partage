"""Approved expressive postprocessing, opt-in per voice; legacy audio stays unchanged."""
import math
import subprocess

SCHEMA = 'voicestudio-expressive-postprocessing/v1'


def validate_processing(settings):
    if settings.get('schema') != SCHEMA:
        raise ValueError('Traitement vocal non pris en charge')
    for key, low, high in [('target_segment_lufs', -30, -14), ('peak_limiter_dbfs', -6, -1.5),
                           ('limiter_attack_ms', .1, 80), ('limiter_release_ms', 1, 8000)]:
        value = settings[key]
        if not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
            raise ValueError('Réglage audio invalide : ' + key)
    if settings['oversampling_factor'] != 4:
        raise ValueError('Le traitement validé utilise un suréchantillonnage par quatre')
    for curve in settings['equalization_by_style'].values():
        frequencies, gains = curve['centers_hz'], curve['gain_db']
        if not 1 <= len(frequencies) == len(gains) <= 8:
            raise ValueError('Égalisation invalide')
        if any(not math.isfinite(v) or not 0 < v < 12000 for v in frequencies):
            raise ValueError('Fréquence d’égalisation invalide')
        if any(not math.isfinite(v) or abs(v) > 3 for v in gains):
            raise ValueError('Gain d’égalisation invalide')
        if not math.isfinite(curve['q']) or not .1 <= curve['q'] <= 5:
            raise ValueError('Largeur d’égalisation invalide')


def equalization_filters(curve, sr):
    import numpy as np
    result = []
    for frequency, gain in zip(np.asarray(curve['centers_hz']), np.asarray(curve['gain_db'])):
        amplitude = 10 ** (gain / 40)
        omega = 2 * np.pi * frequency / sr
        alpha = np.sin(omega) / (2 * curve['q'])
        numerator = np.array([1 + alpha * amplitude, -2 * np.cos(omega), 1 - alpha * amplitude])
        denominator = np.array([1 + alpha / amplitude, -2 * np.cos(omega), 1 - alpha / amplitude])
        result.append(np.r_[numerator / denominator[0], denominator / denominator[0]])
    return np.array(result)


def process_expressive_segment(samples, settings, style, sr=24000):
    import numpy as np
    import soundfile as sf
    from scipy.signal import sosfilt
    from .audio import measure, ffmpeg, temporary_directory
    validate_processing(settings)
    if sr != 24000:
        raise ValueError('Le traitement V5 est défini à 24 kHz')
    x = np.asarray(samples, dtype=np.float32).copy()
    if not len(x) or x.ndim != 1 or not np.isfinite(x).all():
        raise ValueError('Audio vide ou invalide')
    frame = round(sr * settings['frame_ms'] / 1000)
    blocks = np.pad(x, (0, (-len(x)) % frame)).reshape(-1, frame)
    active = np.flatnonzero(np.sqrt(np.mean(blocks * blocks, axis=1)) > settings['rms_threshold'])
    if not len(active):
        raise ValueError('Le moteur n’a produit que du silence')
    margin = sr * settings['keep_margin_ms'] / 1000
    begin = max(0, int(active[0] * frame - margin))
    end = min(len(x), int((active[-1] + 1) * frame + margin))
    x = x[begin:end].copy()
    fade = min(round(sr * settings['edge_fade_ms'] / 1000), len(x) // 4)
    if fade:
        x[:fade] *= np.linspace(0, 1, fade)
        x[-fade:] *= np.linspace(1, 0, fade)
    curve = settings['equalization_by_style'].get(style)
    if curve is not None:
        x = sosfilt(equalization_filters(curve, sr), x).astype(np.float32)
    target = settings['target_segment_lufs']
    with temporary_directory() as folder:
        source, output = folder / 'source.wav', folder / 'limite.wav'
        sf.write(source, x, sr, subtype='FLOAT')
        before = measure(source)
        gain = target - float(before['input_i'])
        if not math.isfinite(gain):
            raise ValueError('Niveau de parole non mesurable')
        for attempt in range(5):
            filters = (f"volume={gain:.8f}dB,aresample={sr * 4},"
                       f"alimiter=limit={10 ** (settings['peak_limiter_dbfs'] / 20):.9f}:"
                       f"attack={settings['limiter_attack_ms']:g}:release={settings['limiter_release_ms']:g}:"
                       f"level=false:latency=true,aresample={sr}")
            subprocess.run([ffmpeg(), '-v', 'error', '-nostdin', '-y', '-i', str(source), '-af', filters,
                            '-ac', '1', '-ar', str(sr), '-c:a', 'pcm_f32le', str(output)],
                           check=True, capture_output=True)
            y, _ = sf.read(output, dtype='float32')
            after = measure(output)
            error = target - float(after['input_i'])
            if abs(error) <= .12:
                break
            gain += error
        if not math.isfinite(error) or abs(error) > settings['calibration_tolerance_lu']:
            raise ValueError('Cible LUFS non atteinte')
        if len(y) != len(x) or not np.isfinite(y).all():
            raise ValueError('Le traitement a modifié la durée ou produit un signal invalide')
        return y
