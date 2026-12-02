#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Скачивание моделей Sketchfab ТОЛЬКО с некоммерческими лицензиями.

Важно:
  * В репозиторий ключ не кладём. Задайте переменную окружения
        export SKETCHFAB_API_KEY=ваш_ключ
    или положите ключ в ~/.config/shopsim/sketchfab_token (chmod 600).
  * Параметр license в поиске Sketchfab ненадёжен (проверено: в выдаче
    попадаются CC BY и Standard). Поэтому лицензия каждой модели
    проверяется по её UID через /v3/licenses перед скачиванием.
  * По умолчанию берутся CC BY-NC и CC BY-NC-SA. CC BY-NC-ND исключён:
    игра упрощает и изменяет модели, а ND запрещает распространение
    производных. Включить можно флагом --include-nd, но тогда модель
    нельзя изменять/упрощать.
  * Скачанное — в assets_sources/sketchfab/<uid>/ вместе с metadata.json
    и LICENSE.txt. Для LICENSES.md пишется credits.csv.

Примеры:
  python3 tools/sketchfab_fetch.py --dry-run --preset beijing
  python3 tools/sketchfab_fetch.py --preset beijing --limit 12
  python3 tools/sketchfab_fetch.py --query "stone lion" --tags lion --limit 3
  python3 tools/sketchfab_fetch.py --uid 96340701c2ed4d37851c7d9109eee9c0
"""
import argparse
import csv
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

API = "https://api.sketchfab.com/v3"
ROOT = Path(__file__).resolve().parent.parent
OUT_DEFAULT = ROOT / "assets_sources" / "sketchfab"
NC_SLUGS = {"by-nc", "by-nc-sa"}


def token():
    t = os.environ.get("SKETCHFAB_API_KEY", "").strip()
    if t:
        return t
    for p in (Path.home() / ".config/shopsim/sketchfab_token",
              Path.home() / ".sketchfab_api_key"):
        if p.is_file():
            return p.read_text(encoding="utf-8").strip()
    sys.exit("Нет API-ключа: export SKETCHFAB_API_KEY=... "
             "или ~/.config/shopsim/sketchfab_token")


def get(url, key=None, raw=False, tries=4):
    headers = {"User-Agent": "ShopSim-asset-fetch/1.0"}
    if key:
        headers["Authorization"] = "Token " + key
    for n in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
                return data if raw else json.loads(data.decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f"HTTP {e.code}: ключ отклонён или нет прав на скачивание: {url}")
            if e.code == 429 or e.code >= 500:
                time.sleep(2 ** n)
                continue
            raise
        except urllib.error.URLError:
            time.sleep(2 ** n)
    sys.exit(f"Не удалось получить {url} (сеть заблокирована?)")


def license_map():
    data = get(API + "/licenses")
    return {x["uid"]: x for x in data["results"]}


def search(q, tags, count, key):
    params = {"q": q, "downloadable": "true", "count": min(count, 24),
              "sort_by": "-likeCount"}
    if tags:
        params["tags"] = ",".join(tags)
    url = API + "/models?" + urllib.parse.urlencode(params)
    out, seen = [], set()
    while url and len(out) < count:
        data = get(url, key)
        for m in data["results"]:
            if m["uid"] not in seen:
                seen.add(m["uid"])
                out.append(m)
        url = data.get("next")
        if len(out) >= count:
            break
    return out[:count]


def license_slug(model, lmap):
    lic = model.get("license") or {}
    info = lmap.get(lic.get("uid"), {})
    return info.get("slug") or lic.get("slug") or "unknown", info


def download_model(model, slug, linfo, outdir, key, dry):
    uid = model["uid"]
    author = (model.get("user") or {}).get("username", "?")
    name = model.get("name", uid)
    faces = model.get("faceCount")
    dest = outdir / uid
    meta = {
        "uid": uid,
        "name": name,
        "author": author,
        "viewer_url": model.get("viewerUrl"),
        "license_slug": slug,
        "license_label": linfo.get("label"),
        "license_url": linfo.get("url"),
        "face_count": faces,
        "vertex_count": model.get("vertexCount"),
        "tags": [t["name"] for t in model.get("tags", [])],
        "downloaded_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "source": "Sketchfab",
    }
    print(f"  + {name} | {author} | {slug} | {faces} tri | {uid}")
    if dry:
        return meta
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (dest / "LICENSE.txt").write_text(
        f"{name}\nАвтор: {author}\nИсточник: {model.get('viewerUrl')}\n"
        f"Лицензия: {linfo.get('label')} ({linfo.get('url')})\n"
        f"UID: {uid}\nСкачано: {meta['downloaded_at']}\n"
        "Модель изменена/упрощена для ShopSim; производная распространяется "
        "на тех же условиях (для BY-NC-SA).\n", encoding="utf-8")
    if (dest / "model.zip").exists() or any(dest.glob("*.gltf")) or any(dest.glob("*.glb")):
        print("    уже скачано, пропуск")
        return meta
    info = get(f"{API}/models/{uid}/download", key)
    choice = info.get("gltf") or info.get("glb") or info.get("source")
    if not choice:
        print("    нет доступного архива")
        return meta
    blob = get(choice["url"], key, raw=True)
    archive = dest / "model.zip"
    archive.write_bytes(blob)
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            z.extractall(dest)
        archive.unlink()
    except zipfile.BadZipFile:
        archive.rename(dest / ("model.glb" if "glb" in choice.get("type", "") else "model.bin"))
    time.sleep(0.5)
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--preset", choices=["beijing"])
    ap.add_argument("--query")
    ap.add_argument("--tags", default="")
    ap.add_argument("--uid", help="скачать одну модель по UID")
    ap.add_argument("--limit", type=int, default=10, help="сколько всего моделей")
    ap.add_argument("--per-query", type=int, default=4)
    ap.add_argument("--out", default=str(OUT_DEFAULT))
    ap.add_argument("--max-faces", type=int, default=60000)
    ap.add_argument("--include-nd", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    key = token()
    lmap = license_map()
    allowed = set(NC_SLUGS)
    if a.include_nd:
        allowed.add("by-nc-nd")
    outdir = Path(a.out)
    outdir.mkdir(parents=True, exist_ok=True)

    jobs = []
    if a.uid:
        jobs.append(({"q": "", "tags": []}, 1))
    elif a.preset:
        cfg = json.loads((ROOT / "assets_sources" / f"sketchfab_{a.preset}.json").read_text(encoding="utf-8"))
        for q in cfg["queries"]:
            jobs.append((q, cfg.get("per_query", a.per_query)))
    else:
        if not a.query:
            ap.error("нужен --query, --preset или --uid")
        jobs.append(({"q": a.query, "tags": [t for t in a.tags.split(",") if t]}, a.per_query))

    credits, total = [], 0
    for job, per_q in jobs:
        if total >= a.limit:
            break
        if a.uid:
            models = [get(f"{API}/models/{a.uid}", key)]
        else:
            print(f"Поиск: {job['q']!r} tags={job.get('tags')} — {job.get('why','')}")
            models = search(job["q"], job.get("tags", []), per_q * 3, key)
        for m in models:
            if total >= a.limit:
                break
            slug, linfo = license_slug(m, lmap)
            if slug not in allowed:
                print(f"  - пропуск {m.get('name')!r}: лицензия {slug}")
                continue
            faces = m.get("faceCount") or 0
            if faces > a.max_faces:
                print(f"  - пропуск {m.get('name')!r}: {faces} tri > {a.max_faces}")
                continue
            credits.append(download_model(m, slug, linfo, outdir, key, a.dry_run))
            total += 1
    if credits and not a.dry_run:
        with (outdir / "credits.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["uid", "name", "author", "license_slug",
                                              "license_label", "license_url", "viewer_url",
                                              "face_count"])
            w.writeheader()
            for c in credits:
                w.writerow({k: c.get(k) for k in w.fieldnames})
    print(f"Готово: {total} моделей -> {outdir}")


if __name__ == "__main__":
    main()