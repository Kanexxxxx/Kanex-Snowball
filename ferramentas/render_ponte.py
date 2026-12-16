"""Render the Snowball paper-bridge sequence from its master still using FFmpeg."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/brand/ponte-fonte.jpg"
MOVIE = ROOT / "assets/brand/ponte.mp4"  # passo intermediário do GIF; o portal não usa a ponte
GIF = ROOT / "assets/brand/ponte.gif"


def render():
    # Track the three structures from the fold to the completed bridge. Pause on
    # each subject; ease the camera between stops rather than panning at one speed.
    def ease(start, length):
        part = f"clip((n-{start})/{length},0,1)"
        return f"({part})*({part})*(3-2*({part}))"

    camera = f"(iw-ow)*(0.47*{ease(22,52)}+0.53*{ease(98,58)})"
    frame = f"crop=1086:724:x='{camera}':y=0,scale=720:480:flags=lanczos"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "20", "-i", str(SOURCE), "-vf", frame,
                    "-frames:v", "200", "-an", "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(MOVIE)], check=True)
    palette = "fps=8,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MOVIE),
                    "-filter_complex", palette, "-loop", "0", str(GIF)], check=True)


if __name__ == "__main__":
    render()
