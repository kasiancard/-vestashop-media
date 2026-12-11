#!/usr/bin/env python3
"""Download one public image URL into the shared media repository."""
import ipaddress
import os
import socket
from pathlib import Path
from urllib.parse import urlparse

import requests

MAX_BYTES = 20 * 1024 * 1024
url = os.environ["SOURCE_URL"].strip()
relative = os.environ["DESTINATION_PATH"].strip().replace("\\", "/")

parsed = urlparse(url)
if parsed.scheme != "https" or not parsed.hostname:
    raise SystemExit("Only public HTTPS image URLs are accepted.")
if parsed.username or parsed.password:
    raise SystemExit("URLs containing credentials are not accepted.")

host = parsed.hostname
try:
    addresses = {item[4][0] for item in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)}
except socket.gaierror as exc:
    raise SystemExit(f"Could not resolve source host: {exc}")
if not addresses or any(not ipaddress.ip_address(addr).is_global for addr in addresses):
    raise SystemExit("The source host must resolve only to public IP addresses.")

dest = Path(relative)
if dest.is_absolute() or ".." in dest.parts or not relative.startswith("assets/"):
    raise SystemExit("Destination must be a safe path inside assets/.")
if dest.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}:
    raise SystemExit("Use an image extension: jpg, jpeg, png, webp, gif, or avif.")
if dest.exists():
    raise SystemExit(f"Destination already exists; choose another filename: {dest}")

with requests.get(url, stream=True, timeout=(20, 60), headers={"User-Agent": "VestaShop-Media-Library/1.0"}) as response:
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "").split(";")[0].lower()
    if not content_type.startswith("image/"):
        raise SystemExit(f"Source did not return an image (Content-Type: {content_type}).")
    length = int(response.headers.get("Content-Length", "0") or 0)
    if length > MAX_BYTES:
        raise SystemExit("Image exceeds the 20 MB upload limit.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with dest.open("wb") as output:
        for chunk in response.iter_content(1024 * 256):
            if not chunk:
                continue
            total += len(chunk)
            if total > MAX_BYTES:
                output.close()
                dest.unlink(missing_ok=True)
                raise SystemExit("Image exceeded the 20 MB upload limit while downloading.")
            output.write(chunk)

print(f"Saved {dest} ({total} bytes, {content_type}).")
