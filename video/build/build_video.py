"""Build a narrated video from exported slides (slides/sNN.png) and narration_script.py (SCRIPT dict).
Usage (from video_build/): uv run --with edge-tts python -X utf8 build_video.py [VOICE] [RATE]
Set ANIM / ANIM_SLIDE for a slide that plays a video clip instead of a still image."""
import asyncio, json, subprocess, sys, textwrap
from pathlib import Path
import edge_tts
from narration_script import SCRIPT

B = Path(__file__).parent
VOICE = sys.argv[1] if len(sys.argv) > 1 else "en-US-AndrewMultilingualNeural"
RATE = sys.argv[2] if len(sys.argv) > 2 else "-2%"
AUD, SEG = B / "audio", B / "segments"
AUD.mkdir(exist_ok=True); SEG.mkdir(exist_ok=True)
ANIM, ANIM_SLIDE = B.parent / "figures" / "animation.mp4", None   # e.g. 9
OUT = B.parent / "Sharia_Hotel_ABSA_LLM_Walkthrough.mp4"
LEAD, GAP, TAIL, FPS = 0.7, 0.55, 1.0, 25


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout.strip())


async def tts(text, out):
    if out.exists() and out.stat().st_size > 1000:
        return
    for _ in range(4):
        try:
            await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(out)); return
        except Exception as e:
            print("retry", out.name, e); await asyncio.sleep(3)
    raise RuntimeError(out)


async def all_tts():
    sem = asyncio.Semaphore(4)
    async def one(t, o):
        async with sem: await tts(t, o)
    await asyncio.gather(*[one(t, AUD / f"s{s:02d}_p{i}.mp3") for s, ps in SCRIPT.items() for i, t in enumerate(ps)])

asyncio.run(all_tts())


def ts(x):
    h, m, s = int(x // 3600), int(x % 3600 // 60), x % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"

srt, clock, seglist = [], 0.0, []
for s, paras in SCRIPT.items():
    n, t, inputs = len(paras), LEAD, []
    for i, text in enumerate(paras):
        f = AUD / f"s{s:02d}_p{i}.mp3"; d = dur(f)
        srt.append((clock + t, clock + t + d, text)); t += d + (GAP if i < n - 1 else 0)
        inputs += ["-i", str(f)]
    chain = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono[a{i}];" for i in range(n))
    pads = "".join(f"[a{i}]apad=pad_dur={GAP if i < n - 1 else TAIL}[b{i}];" for i in range(n))
    cat = "".join(f"[b{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[c];[c]adelay={int(LEAD*1000)}[out]"
    wav = SEG / f"s{s:02d}.wav"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", chain + pads + cat, "-map", "[out]", str(wav)])
    total = dur(wav)
    vf = f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=white,fps={FPS},format=yuv420p"
    if s == ANIM_SLIDE and ANIM.exists():
        vin = ["-i", str(ANIM)]; vf += f",tpad=stop_mode=clone:stop_duration={max(0.0, total - dur(ANIM)):.2f}"; tune = "film"
    else:
        vin = ["-loop", "1", "-framerate", str(FPS), "-i", str(B / "slides" / f"s{s:02d}.png")]; tune = "stillimage"
    mp4 = SEG / f"s{s:02d}.mp4"
    run(["ffmpeg", "-y", *vin, "-i", str(wav), "-map", "0:v", "-map", "1:a", "-vf", vf, "-t", f"{total:.3f}",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", tune,
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "1", str(mp4)])
    seglist.append(mp4); clock += dur(mp4)
    print(f"slide {s:2d}: {total:6.1f} s  (cum {clock/60:5.2f} min)")

(SEG / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in seglist), encoding="utf-8")
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(SEG / "list.txt"), "-c", "copy", "-movflags", "+faststart", str(OUT)])
OUT.with_suffix(".srt").write_text("\n".join(
    f"{k}\n{ts(a)} --> {ts(b)}\n" + "\n".join(textwrap.wrap(x, 90)) + "\n" for k, (a, b, x) in enumerate(srt, 1)), encoding="utf-8")
print(json.dumps({"video": str(OUT), "minutes": round(dur(OUT) / 60, 2),
                  "words": sum(len(t.split()) for ps in SCRIPT.values() for t in ps), "voice": VOICE, "rate": RATE}))
