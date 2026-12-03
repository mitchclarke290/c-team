#!/usr/bin/env python3
"""
Upload large video to Meta using Resumable / Chunked Upload API.
"""
import os
import sys
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta_api import act_digits, load_token

def upload_chunked_video(act_id: str, video_path: str, title: str) -> str:
    token = load_token()
    act = act_digits(act_id)
    file_size = os.path.getsize(video_path)
    print(f"Uploading {video_path} ({file_size / (1024*1024):.1f} MB) to act_{act}...")

    # Step 1: Start
    url = f"https://graph.facebook.com/v23.0/act_{act}/advideos"
    start_payload = {
        "access_token": token,
        "upload_phase": "start",
        "file_size": file_size,
    }
    r = requests.post(url, data=start_payload, timeout=60)
    start_res = r.json()
    if "upload_session_id" not in start_res:
        sys.exit(f"Failed to start video upload: {start_res}")

    session_id = start_res["upload_session_id"]
    video_id = start_res.get("video_id")
    start_offset = int(start_res["start_offset"])
    end_offset = int(start_res["end_offset"])
    print(f"Started upload session: {session_id} (video_id: {video_id})")

    # Step 2: Transfer
    chunk_size = 10 * 1024 * 1024  # 10 MB chunks
    with open(video_path, "rb") as f:
        while start_offset < file_size:
            chunk_length = min(chunk_size, file_size - start_offset)
            f.seek(start_offset)
            chunk_data = f.read(chunk_length)

            transfer_payload = {
                "access_token": token,
                "upload_phase": "transfer",
                "upload_session_id": session_id,
                "start_offset": start_offset,
            }
            files = {"video_file_chunk": ("chunk", chunk_data, "application/octet-stream")}
            tr = requests.post(url, data=transfer_payload, files=files, timeout=120)
            t_res = tr.json()
            if "start_offset" not in t_res:
                sys.exit(f"Transfer error at offset {start_offset}: {t_res}")

            start_offset = int(t_res["start_offset"])
            pct = (start_offset / file_size) * 100
            print(f" -> Transferred: {start_offset / (1024*1024):.1f} / {file_size / (1024*1024):.1f} MB ({pct:.1f}%)")

    # Step 3: Finish
    finish_payload = {
        "access_token": token,
        "upload_phase": "finish",
        "upload_session_id": session_id,
        "title": title,
    }
    fr = requests.post(url, data=finish_payload, timeout=60)
    finish_res = fr.json()
    print("Finish response:", finish_res)
    if finish_res.get("success") or finish_res.get("id") or video_id:
        final_id = finish_res.get("id") or video_id
        print(f"Successfully uploaded video! ID: {final_id}")
        return str(final_id)
    sys.exit(f"Finish failed: {finish_res}")

if __name__ == "__main__":
    vid_path = "/Users/mitchellclarke/Documents/Pro Assets/Auto Image/AI_Video1_V3.mp4"
    act = "act_2028558907792338"
    vid_id = upload_chunked_video(act, vid_path, "Auto Image Remote Start Video 1 V3")
    print("Video ID:", vid_id)
