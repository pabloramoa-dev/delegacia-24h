"""Confere o MP4 antes de publicar: formato, duração, som e tela preta. python -m dvh.qa video.mp4"""
import json, re, subprocess, sys
f = sys.argv[1]; d = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f])); v = next(s for s in d["streams"] if s["codec_type"] == "video"); a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None); dur = float(d["format"]["duration"]); mb = int(d["format"]["size"]) / 1e6; E = []
if (v["width"], v["height"]) != (1080, 1920): E.append("não é 1080x1920")
if not 45 <= dur <= 170: E.append(f"duração {dur:.0f}s fora de 45 a 170")
if mb > 95: E.append(f"{mb:.0f} MB: grande demais")
if not a: E.append("sem áudio")
r = subprocess.run(["ffmpeg", "-i", f, "-vf", "fps=2,scale=108:-1,blackdetect=d=2:pix_th=0.06:pic_th=0.99", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; l = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
if "black_start" in r: E.append("trecho de tela preta com mais de 2 s")
if not -17 <= l <= -11: E.append(f"volume {l} LUFS")
print(f"{dur:.1f}s {mb:.0f}MB {l}LUFS", "ERROS: " + "; ".join(E) if E else "ok"); sys.exit(bool(E))
