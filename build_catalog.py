"""Builds models.json from the curated list below, filling sizes and sha256 from Hugging Face.
Edit CURATED, run `python3 build_catalog.py`, commit models.json. The VPS mirrors it for the app."""
import json, subprocess, sys, datetime

CURATED = [
  {"id": "gemma-4-e2b-abliterated", "name": "Gemma 4 E2B", "rank": 1, "tier": "weak",
   "repo": "huihui-ai/Huihui-gemma-4-E2B-it-qat-q4_0-unquantized-abliterated-GGUF",
   "files": {"Q4_K": "Huihui-gemma-4-E2B-it-qat-q4_0-unquantized-abliterated-Q4_K.gguf"},
   "moe": False, "kv_gb_32k": 0.5,
   "description": {"en": "Small and quick. For laptops and computers with 8 GB of memory.",
                   "ru": "Маленькая и быстрая. Для ноутбуков и компьютеров с 8 ГБ памяти."}},
  {"id": "gemma-4-e4b-abliterated", "name": "Gemma 4 E4B", "rank": 2, "tier": "medium",
   "repo": "DuoNeural/Gemma-4-E4B-Abliterated-GGUF",
   "files": {"Q4_K_M": "Gemma-4-E4B-Abliterated.Q4_K_M.gguf"},
   "moe": False, "kv_gb_32k": 0.8,
   "description": {"en": "Balanced quality and speed for 12-16 GB computers.",
                   "ru": "Баланс качества и скорости для компьютеров с 12–16 ГБ памяти."}},
  {"id": "gemma-4-12b-abliterated", "name": "Gemma 4 12B", "rank": 3, "tier": "medium",
   "repo": "huihui-ai/Huihui-gemma-4-12B-it-qat-q4_0-unquantized-abliterated-GGUF",
   "files": {"Q4_K": "Huihui-gemma-4-12B-it-qat-q4_0-unquantized-abliterated-Q4_K.gguf"},
   "moe": False, "kv_gb_32k": 2.0,
   "description": {"en": "Noticeably smarter. Needs 16 GB of memory or a graphics card with 12 GB.",
                   "ru": "Заметно умнее. Нужно 16 ГБ памяти или видеокарта с 12 ГБ."}},
  {"id": "qwen3.8-27b-abliterated", "name": "Qwen3.8 27B", "rank": 5, "tier": "strong",
   "repo": "Blackfrost-AI/Qwen3.8-27B-ABLITERATED-GGUF",
   "files": {"Q4_K_M": "Qwen3.8-27B-ABLITERATED-Q4_K_M.gguf", "Q5_K_M": "Qwen3.8-27B-ABLITERATED-Q5_K_M.gguf",
             "Q6_K": "Qwen3.8-27B-ABLITERATED-Q6_K.gguf", "Q8_0": "Qwen3.8-27B-ABLITERATED-Q8_0.gguf"},
   "moe": False, "kv_gb_32k": 2.0,
   "description": {"en": "Strong reasoning. For 24-32 GB graphics cards or Macs with 32 GB and more.",
                   "ru": "Сильные рассуждения. Для видеокарт 24–32 ГБ или Mac с 32 ГБ и больше."}},
  {"id": "qwen4-35b-a3b-abliterated", "name": "Qwen4 35B-A3B", "rank": 6, "tier": "very_strong",
   "repo": "orcarouter/Qwen4-35B-A3B-abliterated-GGUF",
   "files": {"Mix-31G": "Qwen4-35B-A3B-abliterated-Mix-31G.gguf", "Mix-33G": "Qwen4-35B-A3B-abliterated-Mix-33G.gguf"},
   "moe": True, "kv_gb_32k": 0.7,
   "description": {"en": "The strongest. Mixture of experts: fast for its size, can run partly on the CPU. 32-64 GB.",
                   "ru": "Самая сильная. Смесь экспертов: быстрая для своего размера, может частично работать на процессоре. 32–64 ГБ."}},
]
# Translation-only models (the Translation specialist's videos and recordings). A separate list, so app versions
# before 0.1.7 never offer them as chat models. better_than_rank: chat models up to this rank translate worse.
TRANSLATION = [
  {"id": "translategemma-4b", "name": "TranslateGemma 4B", "rank": 1, "tier": "weak", "better_than_rank": 2,
   "repo": "bullerwins/translategemma-4b-it-GGUF",
   "files": {"Q4_K_M": "translategemma-4b-it-Q4_K_M.gguf", "Q6_K": "translategemma-4b-it-Q6_K.gguf",
             "Q8_0": "translategemma-4b-it-Q8_0.gguf"},
   "moe": False, "kv_gb_32k": 0.8,
   "description": {"en": "Google's translation model, 55 languages. Translates only: it cannot chat or follow instructions. "
                         "Videos and recordings in the Translation specialist come out more accurate than with a small chat model.",
                   "ru": "Модель Google для перевода, 55 языков. Только переводит: не умеет общаться и выполнять просьбы. "
                         "Видео и записи у специалиста «Перевод» получаются точнее, чем с маленькой моделью для чата."}},
  {"id": "translategemma-12b", "name": "TranslateGemma 12B", "rank": 2, "tier": "medium", "better_than_rank": 3,
   "repo": "bullerwins/translategemma-12b-it-GGUF",
   "files": {"Q4_K_M": "translategemma-12b-it-Q4_K_M.gguf", "Q6_K": "translategemma-12b-it-Q6_K.gguf",
             "Q8_0": "translategemma-12b-it-Q8_0.gguf"},
   "moe": False, "kv_gb_32k": 1.8,
   "description": {"en": "The larger translation model, 55 languages, close to big online translators. Translates only: "
                         "it cannot chat. For graphics cards with 10 GB or Macs with 16 GB and more.",
                   "ru": "Большая модель для перевода, 55 языков, близко к большим онлайн-переводчикам. Только переводит: "
                         "не умеет общаться. Для видеокарт от 10 ГБ или Mac от 16 ГБ."}},
]
EMBEDDING = {"id": "bastywin-bge-m3", "name": "bge-m3 (search)", "file": "bge-m3-q8_0.gguf",
             "url": "https://ai.bastyon.mobi/dl/bge-m3-q8_0.gguf", "pooling": "cls",
             "repo": "ggml-org/bge-m3-Q8_0-GGUF"}
ORDER = ["Q4_K_M", "Q4_K", "Mix-31G", "Q5_K_M", "Mix-33G", "Q6_K", "Q8_0"]


def tree(repo):
    out = subprocess.run(["curl", "-4", "-s", "-m", "60", f"https://huggingface.co/api/models/{repo}/tree/main?recursive=true"],
                         capture_output=True, text=True, check=True).stdout
    return {x["path"]: x for x in json.loads(out)}


def build(m, abliterated=True):
    t = tree(m["repo"])
    quants = []
    for qname, fname in m["files"].items():
        e = t[fname]
        quants.append({"name": qname, "file": fname, "size": e["lfs"]["size"], "sha256": e["lfs"]["oid"],
                       "url": f"https://huggingface.co/{m['repo']}/resolve/main/{fname}"})
    quants.sort(key=lambda q: ORDER.index(q["name"]))
    out = {"id": m["id"], "name": m["name"], "rank": m["rank"], "tier": m["tier"], "moe": m["moe"],
           "kv_gb_32k": m["kv_gb_32k"], "context": 32768, "abliterated": abliterated,
           "source": f"https://huggingface.co/{m['repo']}", "description": m["description"],
           "default_quant": quants[0]["name"], "quants": quants}
    if "better_than_rank" in m:
        out["better_than_rank"] = m["better_than_rank"]
    return out


models = [build(m) for m in CURATED]
translation = [build(m, abliterated=False) for m in TRANSLATION]
et = tree(EMBEDDING["repo"])[EMBEDDING["file"]]
emb = {k: v for k, v in EMBEDDING.items() if k != "repo"} | {"size": et["lfs"]["size"], "sha256": et["lfs"]["oid"]}
cat = {"format": 1, "updated": datetime.date.today().isoformat(), "embedding": emb, "models": models,
       "translation": translation}
json.dump(cat, open("models.json", "w"), indent=2, ensure_ascii=False)
print("\n".join(f"{m['name']:16} " + ", ".join(f"{q['name']} {q['size']/1e9:.2f} GB" for q in m["quants"]) for m in models + translation))
