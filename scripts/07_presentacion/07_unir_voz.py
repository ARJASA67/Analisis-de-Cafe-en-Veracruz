"""Pone la voz en el video, frase por frase, en los segundos que calculó 08_ajustar_a_voz.py.

Empareja el volumen de cada audio de outputs/fase7/video/voz/ y baja la música mientras hay voz. No vuelve a generar la animación.
Si se cambia un audio por otro de distinta duración, antes hay que correr 08, 06 y generar el video otra vez.

Uso, desde la raíz: python -X utf8 scripts/07_presentacion/07_unir_voz.py   (o doble clic en UNIR_VOZ.bat)
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("guion", Path(__file__).with_name("03_propuesta_video.py"))
guion = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guion)

VIDEO = guion.SALIDA / "Se_enfria_la_taza.mp4"
FINAL = guion.SALIDA / "Se_enfria_la_taza_con_voz.mp4"
VOZ = guion.SALIDA / "voz"


def ff(*a):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"ffmpeg falló: {r.stderr[-1500:]}")


def dura(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def main():
    reloj = json.loads((guion.SALIDA / "animacion/src/reloj.json").read_text(encoding="utf-8"))
    total, cortes = reloj["total"], reloj["cortes"]
    if reloj.get("prueba"):
        sys.exit("El video está ajustado a la voz de prueba: faltan audios. Hay que correr 08 sin --prueba y volver a generarlo.")
    if abs(dura(VIDEO) - total) > 0.5:
        sys.exit(f"El video dura {dura(VIDEO):.1f} s y debería durar {total:.1f} s: hay que volver a generarlo.")
    for n, d in reloj["duran"].items():
        if not (VOZ / n).exists() or abs(dura(VOZ / n) - d) > 0.15:
            sys.exit(f"{n} falta o ya no dura lo mismo ({d:.1f} s). Hay que volver a ajustar el video a la voz.")
    with tempfile.TemporaryDirectory() as tmp:
        for n in reloj["duran"]:
            ff("-i", VOZ / n, "-vn", "-ac", 1, "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", 48000, Path(tmp) / f"{n}.wav")
        entradas, g = [], []
        for k, c in enumerate(cortes):
            d = c["a"] - c["de"]
            entradas += ["-ss", c["de"], "-t", f"{d:.3f}", "-i", Path(tmp) / f"{c['archivo']}.wav"]
            g.append(f"[{k + 1}:a]afade=t=in:d=0.015,afade=t=out:st={d - .04:.3f}:d=0.04,adelay={round(c['entra'] * 1000)}:all=1[v{k}]")
        g.append("".join(f"[v{k}]" for k in range(len(cortes))) + f"amix=inputs={len(cortes)}:normalize=0:duration=longest,apad,atrim=0:{total:.3f},aformat=channel_layouts=stereo,asplit[voz][llave]")
        g.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo[fondo]")
        g.append("[fondo][llave]sidechaincompress=threshold=0.015:ratio=5:attack=60:release=900[bajo]")
        g.append("[bajo][voz]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89:level=0[out]")
        ff("-i", VIDEO, *entradas, "-filter_complex", ";".join(g), "-map", "0:v", "-map", "[out]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", FINAL)
    print(f"Listo: {FINAL.name} ({guion.reloj(dura(FINAL))}), con {len(cortes)} frases de {len(reloj['duran'])} audios")


if __name__ == "__main__":
    main()
