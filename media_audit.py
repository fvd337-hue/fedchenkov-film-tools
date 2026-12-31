#!/usr/bin/env python3
"""Read-only local media diagnostics, not an automatic grade."""
import argparse, json, subprocess, re
from pathlib import Path
import cv2
import numpy as np

def inspect_video(path, limit):
    cap = cv2.VideoCapture(str(path))
    try:
        if not cap.isOpened():
            raise ValueError("Could not open video")
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        if frame_count < 1:
            raise ValueError("A seekable clip with known frame count is required")
        records = []
        for n in np.unique(np.linspace(0, frame_count - 1, min(limit, frame_count), dtype=int)):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(n))
            ok, frame = cap.read()
            if not ok:
                continue
            image = cv2.resize(frame, (320, 180), interpolation=cv2.INTER_AREA)
            rgb = image[..., ::-1].astype(np.float32)/255
            luma = rgb @ np.array([.2126,.7152,.0722], dtype=np.float32)
            p = np.percentile(luma, [1, 50, 99])
            records.append({
                "frame": int(n), "time_s": round(float(n/fps),3) if fps>0 else None,
                "display_luma_p01_p50_p99": [round(float(x),4) for x in p],
                "near_black_fraction": round(float(np.mean(luma<.02)),4),
                "near_white_fraction": round(float(np.mean(luma>.98)),4),
                "rgb_mean": [round(float(x),4) for x in rgb.mean(axis=(0,1))]
            })
        if not records:
            raise ValueError("No readable samples")
        return {"frame_count":frame_count,"fps":fps,"samples":records,
                "note":"Decoded display RGB only; not calibrated IRE, scene-linear exposure, gamut, skin-tone, HDR or legal-range measurement."}
    finally:
        cap.release()

def inspect_audio(path, ffmpeg):
    p = subprocess.run([ffmpeg,"-nostdin","-hide_banner","-i",str(path),"-vn",
                        "-af","loudnorm=I=-16:TP=-1:LRA=11:print_format=json",
                        "-f","null","-"], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError("Audio measurement failed: check that an audio stream and loudnorm are available")
    start=p.stderr.rfind("{")
    end=p.stderr.rfind("}")
    if start==-1 or end<start:
        raise RuntimeError("No loudnorm measurement found")
    d=json.loads(p.stderr[start:end+1])
    return {"integrated_lufs":d["input_i"],"true_peak_dbtp":d["input_tp"],
            "loudness_range_lu":d["input_lra"],"note":"Measurement only, first audio stream; no file changes."}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path); p.add_argument("--samples",type=int,default=12)
    p.add_argument("--audio",action="store_true"); p.add_argument("--ffmpeg",default="ffmpeg")
    a=p.parse_args()
    if not 1<=a.samples<=1000: p.error("--samples must be between 1 and 1000")
    result={"video":inspect_video(a.input,a.samples)}
    if a.audio: result["audio"]=inspect_audio(a.input,a.ffmpeg)
    print(json.dumps(result,indent=2,allow_nan=False))
