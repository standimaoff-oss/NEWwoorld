#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Скачивание CC0 PBR-текстур и HDRI с Poly Haven для ShopSim.

Ключ не нужен: Poly Haven отдаёт всё под CC0 1.0.
Файлы складываются в assets_sources/polyhaven/{textures,hdris}/<slug>/,
рядом пишется credits.csv для LICENSES.md.

Примеры:
  python3 tools/polyhaven_fetch.py --preset beijing
  python3 tools/polyhaven_fetch.py --hdri aarfontein_dawn --res 2k
  python3 tools/polyhaven_fetch.py --texture granite_tile --res 1k
"""
import argparse
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.polyhaven.com"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets_sources" / "polyhaven"


def get(url, raw=False, tries=4):
    for n in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ShopSim-asset-fetch/1.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
                return data if raw else json.loads(data.decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 ** n)
        except urllib.error.URLError:
            time.sleep(2 ** n)
    sys.exit(f"Не удалось получить {url} (сеть заблокирована?)")


def pick_file(entry, res):
    """entry = files[map][res] -> выбираем jpg/png/exr/hdr."""
    if not entry:
        return None
    for ext in ("jpg", "png", "exr", "hdr"):
        if ext in entry:
            return entry[ext]["url"]
    return None


def fetch_asset(slug, kind, res, maps):
    info = get(f"{API}/files/{slug}")
    if not info:
        print(f"  ! {slug}: нет в API")
        return None
    if kind == "hdris":
        url = pick_file((info.get("hdri") or {}).get(res), res)
        if not url:
            print(f"  ! {slug}: нет HDRI {res}")
            return None
        dest = OUT / "hdris" / slug
        dest.mkdir(parents=True, exist_ok=True)
        target = dest / Path(url).name
        target.write_bytes(get(url, raw=True))
        print(f"  + HDRI {slug} {res} -> {target.relative_to(ROOT)}")
    else:
        dest = OUT / "textures" / slug
        dest.mkdir(parents=True, exist_ok=True)
        got = []
        for m in maps:
            url = pick_file((info.get(m) or {}).get(res), res)
            if not url:
                continue
            target = dest / Path(url).name
            target.write_bytes(get(url, raw=True))
            got.append(m)
            time.sleep(0.2)
        print(f"  + PBR {slug} {res}: {', '.join(got) or 'ничего'} -> {dest.relative_to(ROOT)}")
    (dest / "LICENSE.txt").write_text(
        f"{slug}\nИсточник: https://polyhaven.com/a/{slug}\n"
        "Лицензия: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)\n"
        "Указание авторства не обязательно.\n", encoding="utf-8")
    return {"slug": slug, "kind": kind, "url": f"https://polyhaven.com/a/{slug}", "license": "CC0 1.0"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--preset", choices=["beijing"])
    ap.add_argument("--hdri")
    ap.add_argument("--texture")
    ap.add_argument("--res", default=None)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    credits = []
    if a.preset:
        cfg = json.loads((ROOT / "assets_sources" / f"polyhaven_{a.preset}.json").read_text(encoding="utf-8"))
        res = a.res or cfg.get("resolution", "1k")
        for h in cfg["hdris"]:
            c = fetch_asset(h["slug"], "hdris", res, [])
            if c:
                credits.append(c)
        for t in cfg["textures"]:
            c = fetch_asset(t["slug"], "textures", res, cfg.get("maps", []))
            if c:
                credits.append(c)
    elif a.hdri:
        c = fetch_asset(a.hdri, "hdris", a.res or "1k", [])
        if c:
            credits.append(c)
    elif a.texture:
        c = fetch_asset(a.texture, "textures", a.res or "1k",
                        ["Diffuse", "nor_gl", "rough", "AO", "Displacement"])
        if c:
            credits.append(c)
    else:
        ap.error("нужен --preset, --hdri или --texture")
    if credits:
        with (OUT / "credits.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["slug", "kind", "url", "license"])
            w.writeheader()
            w.writerows(credits)
    print("Готово:", len(credits))


if __name__ == "__main__":
    main()