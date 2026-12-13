"""Build the illustrative, source-linked province flora catalogue.

GBIF rows are a dated snapshot of occurrence records, not native-range data.
"""

import json
from html import unescape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "frontend" / "flora_catalog.json"
RAW = ROOT / "data" / "flora_gbif_raw.json"

OFFICIAL = {
    "TR-71": {
        "scope": "Kırıkkale Valiliğinin il bitki örtüsü anlatımındaki adlar; tür düzeyinde teşhis veya dikim uygunluğu değildir.",
        "source": "https://www.kirikkale.gov.tr/jeolojik-yapi-iklim",
        "names": ["Bodur meşe", "Ardıç", "Yavşan otu", "Üzerlik otu", "Kuşburnu"],
    },
    "TR-74": {
        "scope": "Bartın İl Kültür ve Turizm Müdürlüğünün il bitki örtüsü anlatımındaki adlar; kıyıdaki plantasyonlar dışarıda bırakıldı.",
        "source": "https://bartin.ktb.gov.tr/TR-68967/bitki-ortusu.html",
        "names": ["Meşe", "Kayın", "Gürgen", "Kestane", "Köknar"],
    },
    "TR-76": {
        "scope": "Iğdır 2024 il çevre raporunun flora anlatımındaki adlar; ilde görülme, yerel köken veya dikim uygunluğunu tek başına göstermez.",
        "source": "https://webdosya.csb.gov.tr/db/ced/icerikler/igdir_-cdr2024-20250915143124.pdf#page=60",
        "names": ["Ardıç", "Gürgen", "Huş", "Yabani fiğ", "Yabani yonca"],
    },
    "TR-81": {
        "scope": "Düzce İl Kültür ve Turizm Müdürlüğünün il doğal bitki örtüsü anlatımındaki ağaç adları; tür düzeyi belirtilmiyor.",
        "source": "https://duzce.ktb.gov.tr/TR-211369/iklimi-ve-bitki-ortusu.html",
        "names": ["Gürgen", "Kayın", "Kestane", "Meşe", "Karaçam", "Sarıçam"],
    },
}


def main():
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    assert len(raw) == 77 and len({row["code"] for row in raw}) == 77
    for province in raw:
        code = province["code"]
        if code in OFFICIAL:
            item = OFFICIAL[code]
            data["provinces"][code] = {
                "scope": item["scope"], "source": item["source"],
                "entries": [
                    {"name": name, "group": "Bitki", "scientific_name": None,
                     "status": "İl kaynağında geçer; tür düzeyi belirtilmedi"}
                    for name in item["names"]
                ],
            }
            continue
        entries = []
        for row in province["rows"]:
            assert row["license"] in {
                "http://creativecommons.org/licenses/by/4.0/legalcode",
                "http://creativecommons.org/publicdomain/zero/1.0/legalcode",
            }
            assert row["name"] and isinstance(row["key"], int)
            basis = row["basis"]
            description = {
                "HUMAN_OBSERVATION": "GBIF insan gözlemi",
                "PRESERVED_SPECIMEN": "GBIF koleksiyon örneği",
                "OCCURRENCE": "GBIF varlık kaydı (kanıt türü belirsiz)",
            }.get(basis, "GBIF kaydı")
            entries.append({
                "name": row["name"], "group": "Bitki",
                "scientific_name": row["name"],
                "status": description + "; doğal yayılış doğrulanmadı",
                "source": f"https://www.gbif.org/occurrence/{row['key']}",
                "license": "CC BY 4.0" if "/by/" in row["license"] else "CC0 1.0",
                "dataset": row.get("dataset") or "GBIF occurrence",
            })
        data["provinces"][code] = {
            "scope": (f"{unescape(province['province'])} il adıyla GBIF'de yayımlanan, konumlu ve açık lisanslı "
                      "üç örnek kayıt. Tam flora envanteri, doğal/yerli tür veya dikim önerisi değildir. "
                      "Kayıtların coğrafi ve taksonomik doğruluğu bağımsız olarak doğrulanmadı."),
            "source": "https://www.gbif.org/occurrence/search",
            "entries": entries,
        }
    assert len(data["provinces"]) == 81
    CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
