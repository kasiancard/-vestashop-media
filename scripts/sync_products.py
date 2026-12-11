#!/usr/bin/env python3
"""Download selected public VestaShop WooCommerce product images."""
import json
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

BASE = "https://myvestashop.ir/wp-json/wc/store"
CATEGORIES = {"socks", "beauty-products", "accessories"}
OUT = Path("assets/products")
OUT.mkdir(parents=True, exist_ok=True)
S = requests.Session()
S.headers.update({"User-Agent": "VestaShop-Media-Sync/1.0"})


def get_json(url, params=None):
    r = S.get(url, params=params, timeout=45)
    r.raise_for_status()
    return r.json()


def safe_name(value):
    value = re.sub(r"[^\w\-]+", "-", value, flags=re.UNICODE).strip("-")
    return value[:70] or "product"


def main():
    categories = get_json(f"{BASE}/products/categories", {"per_page": 100})
    selected = [c for c in categories if c.get("slug") in CATEGORIES]
    if not selected:
        raise RuntimeError("None of the configured category slugs were found.")
    manifest = []
    for category in selected:
        page = 1
        while True:
            products = get_json(
                f"{BASE}/products",
                {"per_page": 100, "page": page, "category": category["id"]}
            )
            if not products:
                break
            for p in products:
                images = p.get("images") or []
                if not images:
                    continue
                img = images[0]
                src = img.get("src")
                if not src:
                    continue
                ext = Path(urlparse(src).path).suffix.lower() or ".jpg"
                if ext not in {".jpg", ".jpeg", ".png", ".webp", ".avif"}:
                    ext = ".jpg"
                filename = f'{p.get("id")}-{safe_name(p.get("name", "product"))}{ext}'
                dest = OUT / filename
                try:
                    if not dest.exists():
                        response = S.get(src, timeout=60)
                        response.raise_for_status()
                        dest.write_bytes(response.content)
                    manifest.append({
                        "id": p.get("id"),
                        "name": p.get("name"),
                        "category": category.get("name"),
                        "slug": category.get("slug"),
                        "product_url": p.get("permalink"),
                        "image_url": src,
                        "local_image": str(dest),
                    })
                except Exception as exc:
                    print(f"Image download failed for product {p.get('id')}: {exc}")
            if len(products) < 100:
                break
            page += 1
            time.sleep(0.4)
    Path("manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Synced {len(manifest)} product images.")
    if not manifest:
        raise RuntimeError("No product images were downloaded.")


if __name__ == "__main__":
    main()
