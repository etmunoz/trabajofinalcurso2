# --8<-- encabezado-grupo
# Archivo: tools/transcribir_video.py
# Objetivo: Transcribir a texto el audio de un video, en el equipo y sin enviar nada a terceros.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Transcribe el audio de un video a texto con marcas de tiempo, **localmente**.

## Por qué existe

Las evidencias del canal de voz son videos. Revisarlas exige saber qué se dijo y qué contestó el
sistema; mirarlas una por una en tiempo real no escala ni deja nada citable en la bitácora.

## Por qué local, y no con el reconocedor de macOS

En este equipo `SFSpeechRecognizer` informa `supportsOnDeviceRecognition = False` para `es-CL`
("Required assets are not available"), así que usarlo **enviaría el audio a los servidores de
Apple**. Whisper corre acá: **nada sale del equipo**.

## Por qué el audio se extrae aparte

`faster-whisper` sabe leer un `.mov` por su cuenta, pero lo hace con PyAV, y en PyAV 19 esa ruta
está **rota**: la biblioteca llama a `av.open(..., metadata_errors=...)` y ese argumento ya no
existe (`TypeError`). Antes que fijar una versión vieja de PyAV —que además arrastra el problema a
quien instale esto mañana—, el audio se extrae con la herramienta del sistema y a Whisper se le
entrega un arreglo de muestras, que es la entrada que acepta sin intermediarios:

    macOS   `afconvert`, que viene con el sistema (este Mac **no tiene** ffmpeg)
    otros   `ffmpeg`, si está
    nada    se le pasa la ruta y que lo intente PyAV (puede fallar con PyAV ≥ 19)

16 kHz mono es exactamente lo que Whisper consume; convertir a eso no pierde nada de voz.

## Uso

    uv run --with faster-whisper python tools/transcribir_video.py video.mov [otro.mov ...]
    MODELO=medium ... python tools/transcribir_video.py video.mov    # más lento, más preciso

Deja junto a cada video un `.txt` con marcas de tiempo. Si ya existe, **no lo rehace**: transcribir
es caro y las evidencias no cambian. Borra el `.txt` para repetirlo con otro modelo.
"""
from __future__ import annotations

import array
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

MODELO = os.environ.get("MODELO", "small")
IDIOMA = os.environ.get("IDIOMA", "es")
TASA = 16000  # la que consume Whisper; no tiene sentido darle más


def _hhmmss(s: float) -> str:
    """Objetivo: segundos a mm:ss, para poder citar un minuto exacto del video.
    Entradas: s (float). Salida: str."""
    return f"{int(s) // 60:02d}:{int(s) % 60:02d}"


def _extraer_wav(video: Path, destino: Path) -> bool:
    """Objetivo: dejar en `destino` el audio del video como WAV 16 kHz mono.
    Entradas: video (Path), destino (Path).
    Salida: bool — True si quedó extraído. Errores: no lanza; devuelve False y quien llama decide."""
    if shutil.which("afconvert"):           # macOS, sin instalar nada
        cmd = ["afconvert", "-f", "WAVE", "-d", f"LEI16@{TASA}", "-c", "1",
               str(video), str(destino)]
    elif shutil.which("ffmpeg"):
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
               "-ac", "1", "-ar", str(TASA), "-vn", str(destino)]
    else:
        return False
    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except (subprocess.CalledProcessError, OSError) as e:
        detalle = getattr(e, "stderr", b"") or b""
        print(f"   no se pudo extraer el audio: {detalle.decode(errors='replace').strip()[:200]}")
        return False
    return destino.exists() and destino.stat().st_size > 44  # 44 = cabecera WAV vacía


def _muestras(wav: Path):
    """Objetivo: leer el WAV como las muestras que Whisper espera (float32 en -1..1).
    Entradas: wav (Path) — WAV PCM 16 bits mono.
    Salida: numpy.ndarray float32. Errores: propaga si el WAV no es PCM 16 bits."""
    import numpy as np

    with wave.open(str(wav), "rb") as w:
        if w.getsampwidth() != 2:
            raise ValueError(f"se esperaba PCM 16 bits, vino de {w.getsampwidth() * 8}")
        crudo = w.readframes(w.getnframes())
    enteros = array.array("h")
    enteros.frombytes(crudo)
    return np.asarray(enteros, dtype="float32") / 32768.0


def transcribir(video: Path, modelo) -> Path | None:
    """Objetivo: transcribir un video y dejar el texto a su lado.
    Entradas: video (Path), modelo (WhisperModel ya cargado).
    Salida: Path del `.txt`, o None si falló.
    Errores: los informa y sigue con el siguiente video; un archivo ilegible no detiene el lote."""
    destino = video.with_suffix(".txt")
    if destino.exists():
        print(f"── {video.name}: ya estaba transcrito ({destino.name})")
        return destino
    print(f"── {video.name}: transcribiendo…", flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        # Si no hay extractor, se le pasa la ruta del video y que lo intente PyAV.
        entrada = str(wav) if _extraer_wav(video, wav) else str(video)
        try:
            if entrada == str(wav):
                audio = _muestras(wav)
            else:
                audio = entrada
            # Estos cuatro ajustes no son adorno: con los valores por omisión, la respuesta
            # HABLADA del sistema se perdía entera. En `Prueba_03` había 14 segundos con la misma
            # energía que la voz del usuario y Whisper devolvía cero; eran el asistente diciendo
            # «Para cotizar necesito, ¿cuántas personas?». La voz sintética es más plana y más
            # baja que la humana, así que el detector de voz (VAD) la toma por silencio y los
            # umbrales de descarte la tiran por «poco probable». Para una evidencia hay que
            # transcribir de más y filtrar después, nunca lo contrario.
            segmentos, info = modelo.transcribe(
                audio, language=IDIOMA,
                vad_filter=False,                 # el VAD confunde la voz sintética con silencio
                no_speech_threshold=0.9,          # casi nada se descarta por «no es voz»
                log_prob_threshold=-2.0,          # ni por baja confianza
                condition_on_previous_text=False,  # sin arrastre: evita que un bucle se propague
                beam_size=5)
            lineas = [f"[{_hhmmss(s.start)}] {s.text.strip()}" for s in segmentos]
        except Exception as e:  # noqa: BLE001 - un video ilegible no detiene a los demás
            print(f"   no se pudo: {type(e).__name__}: {e}")
            return None
    cabecera = (f"# {video.name} · duracion {_hhmmss(info.duration)} · idioma {info.language} "
                f"· modelo {MODELO}")
    destino.write_text("\n".join([cabecera, ""] + lineas) + "\n", encoding="utf-8")
    print(f"   -> {destino.name} · {len(lineas)} intervenciones")
    return destino


def main(argv: list[str]) -> int:
    """Objetivo: transcribir los videos que se pasen. Salida: int — código de salida."""
    if not argv:
        print(__doc__)
        return 2
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("Falta faster-whisper. Corre:\n"
              "  uv run --with faster-whisper python tools/transcribir_video.py <video>")
        return 1
    print(f"Modelo '{MODELO}' (se descarga la primera vez). Todo ocurre en este equipo.")
    # int8 en CPU: es lo que hace viable un modelo mediano sin GPU, con pérdida despreciable.
    modelo = WhisperModel(MODELO, device="cpu", compute_type="int8")
    fallos = 0
    for ruta in argv:
        if transcribir(Path(ruta), modelo) is None:
            fallos += 1
    return 1 if fallos else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
