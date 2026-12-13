"""Fetch source-linked, freely licensed plant reference images into the frontend.

Run from the project directory: python scripts/build_flora_photos.py
No images are invented; unidentified names and unavailable media remain fallbacks.
"""
import argparse
import hashlib
import html
import io
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode, urlsplit

import httpx
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
FRONT = ROOT / "frontend"
MANIFEST = FRONT / "flora_photos.json"
PHOTO_DIR = FRONT / "flora_photos"
GBIF = "https://api.gbif.org/v1"
WIKIDATA = "https://www.wikidata.org/w/api.php"
COMMONS = "https://commons.wikimedia.org/w/api.php"
MAX_BYTES = 15 * 1024 * 1024
USER_AGENT = "GolgeKoridor-Flora/1.0 (https://github.com/onurryazgann/hackaton2026; source attribution catalogue)"


def normalized(value):
    return " ".join(str(value or "").lower().split())


def clean(value):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", "", str(value or ""))).split())


def allowed_license(value):
    """Use media license only, never the occurrence's data license."""
    text = normalized(value)
    match = re.search(r"creativecommons\.org/(licenses/(by(?:-sa)?)/([234]\.[05])|publicdomain/zero/(1\.0))(?:/|$)", text)
    if not match:
        # GBIF also serves standardized plain license identifiers.
        match2 = re.fullmatch(r"cc[- ](by(?:[- ]sa)?)[- ]([234]\.[05])", text)
        if match2:
            kind, ver = match2.groups()
            kind = kind.replace(" ", "-")
            return "CC " + kind.upper() + " " + ver, f"https://creativecommons.org/licenses/{kind}/{ver}/"
        if text in {"cc0", "cc0 1.0", "cc0_1_0", "cc0-1.0"}:
            return "CC0 1.0", "https://creativecommons.org/publicdomain/zero/1.0/"
        return None
    if match.group(4):
        return "CC0 1.0", "https://creativecommons.org/publicdomain/zero/1.0/"
    kind, ver = match.group(2), match.group(3)
    return "CC " + kind.upper() + " " + ver, f"https://creativecommons.org/licenses/{kind}/{ver}/"


def secure_url(value):
    if not isinstance(value, str):
        return None
    if value.startswith("http://"):
        value = "https://" + value[7:]
    parts = urlsplit(value)
    return value if parts.scheme == "https" and parts.hostname and not parts.username and not parts.password else None


def json_get(client, url, **params):
    response = client.get(url, params=params)
    response.raise_for_status()
    return response.json()


def gbif_candidates(client, name, keys):
    seen = set()
    for key in keys:
        try:
            record = json_get(client, f"{GBIF}/occurrence/{key}")
        except (httpx.HTTPError, ValueError):
            continue
        seen.add(key)
        yield from gbif_media(name, record, "GBIF")
    try:
        match = json_get(client, f"{GBIF}/species/match", name=name, strict="true")
        if match.get("matchType") != "EXACT" or normalized(match.get("canonicalName")) != normalized(name):
            return
        key = match.get("usageKey")
        if not key:
            return
        rows = json_get(client, f"{GBIF}/occurrence/search", taxonKey=key,
                        mediaType="StillImage", basisOfRecord="HUMAN_OBSERVATION",
                        occurrenceStatus="PRESENT", limit=30).get("results", [])
        for record in rows:
            if record.get("key") not in seen:
                yield from gbif_media(name, record, "GBIF")
    except (httpx.HTTPError, ValueError):
        return


def gbif_media(name, record, provider):
    # Avoid broader taxon matches and specimen scans in this reference-photo list.
    if record.get("basisOfRecord") != "HUMAN_OBSERVATION":
        return
    if normalized(record.get("species")) != normalized(name):
        return
    for media in record.get("media", []):
        if media.get("type") != "StillImage":
            continue
        license_info = allowed_license(media.get("license"))
        author = clean(media.get("creator") or media.get("rightsHolder"))
        url = secure_url(media.get("identifier"))
        if license_info and author and url and record.get("key"):
            yield dict(url=url, source=f"https://www.gbif.org/occurrence/{record['key']}",
                       author=author, license=license_info[0], license_url=license_info[1], provider=provider)


def claim_values(entity, prop):
    for claim in entity.get("claims", {}).get(prop, []):
        if claim.get("rank") != "deprecated":
            value = claim.get("mainsnak", {}).get("datavalue", {}).get("value")
            if isinstance(value, str):
                yield value


def commons_candidates(client, name):
    try:
        search = json_get(client, WIKIDATA, action="wbsearchentities", search=name,
                          language="en", type="item", limit=5, format="json")
        ids = [row["id"] for row in search.get("search", []) if "id" in row]
        if not ids:
            return
        entities = json_get(client, WIKIDATA, action="wbgetentities", ids="|".join(ids),
                            props="claims", format="json").get("entities", {})
        for entity in entities.values():
            if normalized(name) not in {normalized(v) for v in claim_values(entity, "P225")}:
                continue
            for title in claim_values(entity, "P18"):
                result = json_get(client, COMMONS, action="query", titles="File:" + title,
                                  prop="imageinfo", iiprop="url|mime|extmetadata",
                                  iiurlwidth=640, format="json")
                for page in result.get("query", {}).get("pages", {}).values():
                    for item in page.get("imageinfo", []):
                        if item.get("mime") not in {"image/jpeg", "image/png", "image/webp"}:
                            continue
                        md = item.get("extmetadata", {})
                        def value(field):
                            return md.get(field, {}).get("value")
                        license_info = allowed_license(value("LicenseUrl"))
                        author = clean(value("Artist"))
                        url = secure_url(item.get("thumburl") or item.get("url"))
                        source = secure_url(item.get("descriptionurl"))
                        if license_info and author and url and source:
                            yield dict(url=url,source=source,author=author,license=license_info[0],
                                       license_url=license_info[1],provider="Wikimedia Commons / Wikidata P18")
    except (httpx.HTTPError, ValueError):
        return


def save_image(client, url, target):
    data = bytearray()
    with client.stream("GET", url) as response:
        response.raise_for_status()
        if not response.headers.get("content-type", "").lower().startswith("image/"):
            raise ValueError("Response is not an image")
        for chunk in response.iter_bytes():
            data.extend(chunk)
            if len(data) > MAX_BYTES:
                raise ValueError("Image exceeds byte limit")
    with Image.open(io.BytesIO(data)) as im:
        if im.width * im.height > 30_000_000:
            raise ValueError("Image exceeds pixel limit")
        image = ImageOps.exif_transpose(im).convert("RGB")
        image.thumbnail((640, 640), Image.Resampling.LANCZOS)
        if min(image.size) < 120:
            raise ValueError("Image too small")
        temp = target.with_suffix(".tmp")
        image.save(temp, "WEBP", quality=78, method=4)
        temp.replace(target)


def find_photo(item):
    name, keys = item
    filename = hashlib.sha256(normalized(name).encode()).hexdigest()[:16] + ".webp"
    target = PHOTO_DIR / filename
    with httpx.Client(timeout=12, follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
        # Prefer exact existing observation media, then exact GBIF taxon, then exact Wikidata taxon image.
        for candidates in (gbif_candidates(client, name, keys), commons_candidates(client, name)):
            for photo in candidates:
                try:
                    save_image(client, photo["url"], target)
                except (httpx.HTTPError, OSError, ValueError):
                    continue
                return normalized(name), {**photo, "path": "flora_photos/" + filename,
                                          "scientific_name": name, "reference_only": True}
    return normalized(name), None


def write_manifest(photos, identified, unidentified):
    result = {"version": 1, "photos": dict(sorted(photos.items())),
              "coverage": {"identified_names": identified, "photos": len(photos),
                           "unidentified_entries": unidentified}}
    temp = MANIFEST.with_suffix(".tmp")
    temp.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(MANIFEST)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shade-only", action="store_true", help="try only the new shade-tree candidates; preserve existing flora photos")
    parser.add_argument("--limit", type=int, default=None, help="only try N missing names for a pilot run")
    parser.add_argument("--workers", type=int, default=3, choices=range(1,5))
    args = parser.parse_args()
    catalog = json.loads((FRONT / "flora_catalog.json").read_text(encoding="utf-8"))
    names = {}
    unidentified = 0
    for record in catalog["provinces"].values():
        for entry in record.get("entries", []):
            name = entry.get("scientific_name")
            if not name or not name.strip():
                unidentified += 1
                continue
            normalized_name = normalized(name)
            if normalized_name not in names:
                names[normalized_name] = [name, set()]
            match = re.fullmatch(r"https://www\.gbif\.org/occurrence/(\d+)", entry.get("source") or "")
            if match:
                names[normalized_name][1].add(int(match.group(1)))
    shade_path = FRONT / "shade_trees.json"
    shade_names = set()
    if shade_path.exists():
        shade = json.loads(shade_path.read_text(encoding="utf-8"))
        for profile in shade["profiles"].values():
            name = profile["scientific_name"]
            key = normalized(name)
            shade_names.add(key)
            names.setdefault(key, [name, set()])
    PHOTO_DIR.mkdir(exist_ok=True)
    previous = json.loads(MANIFEST.read_text(encoding="utf-8")).get("photos", {}) if MANIFEST.exists() else {}
    photos = {key: value for key, value in previous.items()
              if key in names and re.fullmatch(r"flora_photos/[a-f0-9]{16}\.webp", value.get("path",""))
              and (FRONT / value["path"]).is_file() and value.get("author") and allowed_license(value.get("license_url"))}
    missing = [(name, sorted(keys)) for key, (name, keys) in sorted(names.items()) if key not in photos]
    if args.shade_only:
        missing = [(name, keys) for name, keys in missing if normalized(name) in shade_names]
    if args.limit is not None:
        missing = missing[:max(0,args.limit)]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for key, photo in pool.map(find_photo, missing):
            if photo:
                photos[key] = photo
            print(f"[{len(photos)}/{len(names)}] {key}: {'OK' if photo else 'no eligible image'}", flush=True)
            write_manifest(photos,len(names),unidentified)
    write_manifest(photos,len(names),unidentified)
    print(f"Coverage: {len(photos)}/{len(names)} identified names; {unidentified} unnamed entries use fallback.")
    if shade_names:
        print(f"Shade trees: {len(shade_names.intersection(photos))}/{len(shade_names)} images.")
    if not photos and missing:
        raise SystemExit("No photos collected. Check network access; no fabricated entries were written.")


if __name__ == "__main__":
    main()
