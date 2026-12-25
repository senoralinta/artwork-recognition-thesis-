"""Measure the end-to-end response time of POST /recognize.

Usage (backend must be running):
    python scripts/measure_response_time.py --folder data/test_photos --repeat 3
    python scripts/measure_response_time.py --base-url http://192.168.1.20:8000 --folder phone_photos

Use an existing test account. The password is asked in the terminal (not stored).
Only the Python standard library is used.
Output: a summary table and a CSV file (default: documentation/response-times.csv).
"""
import argparse
import csv
import getpass
import json
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}


def post_form(url, fields):
    data = urllib.parse.urlencode(fields).encode()
    request = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read())


def post_image(url, token, path):
    boundary = uuid.uuid4().hex
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
        f"Content-Type: {mime}\r\n\r\n"
    ).encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    request = urllib.request.Request(url, data=body, method="POST", headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": f"multipart/form-data; boundary={boundary}",
    })
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=120) as response:
        payload = json.loads(response.read())
    return time.perf_counter() - started, payload


def percentile(values, p):
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round(p / 100 * len(ordered) + 0.5) - 1))
    return ordered[index]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--folder", required=True, help="folder with .jpg/.jpeg/.png photos")
    parser.add_argument("--email", help="account e-mail (asked if missing)")
    parser.add_argument("--repeat", type=int, default=1, help="requests per photo")
    parser.add_argument("--out", default="documentation/response-times.csv")
    args = parser.parse_args()

    photos = sorted(p for p in Path(args.folder).rglob("*") if p.suffix.lower() in IMAGE_SUFFIXES)
    if not photos:
        raise SystemExit(f"No photos found in {args.folder}")
    email = args.email or input("E-mail: ")
    password = getpass.getpass("Password: ")
    base = args.base_url.rstrip("/")
    token = post_form(base + "/auth/login", {"username": email, "password": password})["access_token"]

    post_image(base + "/recognize", token, photos[0])  # warm-up request, not counted
    rows = []
    for photo in photos:
        for run in range(args.repeat):
            try:
                seconds, result = post_image(base + "/recognize", token, photo)
            except urllib.error.HTTPError as error:
                print(f"{photo.name}: HTTP {error.code}")
                continue
            top = result["artwork"]["title"] if result["recognized"] else (result["candidates"][0]["artwork"]["title"] if result["candidates"] else "")
            rows.append([photo.name, run + 1, round(seconds, 3), result["recognized"], result["score"], top])
            print(f"{photo.name:40s} {seconds:6.2f} s  recognized={result['recognized']}  score={result['score']}")

    times = [row[2] for row in rows]
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["photo", "run", "seconds", "recognized", "score", "top_title"])
        writer.writerows(rows)
    print("\nRequests:", len(times))
    print("Median : %.2f s" % statistics.median(times))
    print("Mean   : %.2f s" % statistics.mean(times))
    print("p95    : %.2f s" % percentile(times, 95))
    print("Max    : %.2f s" % max(times))
    print("Saved  :", args.out)


if __name__ == "__main__":
    main()
