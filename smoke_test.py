#!/usr/bin/env python3
import tempfile, subprocess, sys, json, os
from pathlib import Path
FF=os.environ.get("FFMPEG","ffmpeg")
FP=os.environ.get("FFPROBE","ffprobe")
ROOT=Path(__file__).resolve().parent
def run(*a, **k):
    return subprocess.run([str(x) for x in a], check=True, **k)
with tempfile.TemporaryDirectory() as td:
    d=Path(td); inp=d/"synthetic.mp4"; out=d/"trail.mp4"
    run(FF,"-v","error","-f","lavfi","-i","testsrc2=size=320x240:rate=25:duration=2",
        "-f","lavfi","-i","sine=frequency=440:sample_rate=48000:duration=2","-c:v","libx264","-c:a","aac","-shortest",inp)
    run(sys.executable,ROOT/"time_trail.py",inp,out,"--ffmpeg",FF,"--duration","2","--width","320","--height","240")
    for video in [out,d/"trail_before.mp4",d/"trail_compare.mp4"]:
        probe=json.loads(run(FP,"-v","error","-select_streams","v:0","-show_entries","stream=nb_frames","-of","json",video,capture_output=True,text=True).stdout)
        assert int(probe["streams"][0]["nb_frames"])==50
        run(FF,"-v","error","-i",video,"-f","null","-")
    result=json.loads(run(sys.executable,ROOT/"media_audit.py",inp,"--samples","5","--audio","--ffmpeg",FF,capture_output=True,text=True).stdout)
    assert len(result["video"]["samples"])==5
    assert "integrated_lufs" in result["audio"]
    print("All smoke tests passed: 3 x 50-frame outputs; video/audio audit.")
