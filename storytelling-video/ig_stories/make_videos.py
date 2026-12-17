"""Turn story cards (dayN_K_name.jpg) into 12 s vertical videos with background music.

usage: python3 ig_stories/make_videos.py OUT_DIR --day N
Music (owner-made Suno tracks in ig_stories/music/):
  fact, quote -> story_1_curious; quiz -> story_2_quiz; answer, next -> story_3_bright.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MUSIC = {"fact": "story_1_curious", "quote": "story_1_curious", "quiz": "story_2_quiz",
         "answer": "story_3_bright", "next": "story_3_bright"}
DUR, FPS = 12, 30


def length(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]))


def make(img, day, k):
    name = img.stem.split("_", 2)[2]
    track = HERE / "music" / f"{MUSIC[name]}.mp3"
    span = max(length(track) - DUR - 1, 1)
    start = (3 + day * 11 + k * 5) % span
    out = img.with_suffix(".mp4")
    frames = DUR * FPS
    vf = (f"scale=2160:3840,zoompan=z='1+0.06*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          f":d={frames}:s=1080x1920:fps={FPS},format=yuv420p")
    af = f"afade=t=in:d=0.6,afade=t=out:st={DUR - 1.2}:d=1.2,loudnorm=I=-16:TP=-1.5"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(img), "-ss", f"{start:.2f}", "-i", str(track),
                    "-t", str(DUR), "-vf", vf, "-af", af, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", "-shortest", str(out)],
                   check=True)
    return out


def main():
    out = Path(sys.argv[1])
    day = int(sys.argv[sys.argv.index("--day") + 1])
    for k, img in enumerate(sorted(out.glob(f"day{day}_*.jpg")), 1):
        print(make(img, day, k))


if __name__ == "__main__":
    main()
