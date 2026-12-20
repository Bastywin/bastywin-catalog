# Bastywin model catalog

`models.json` is the list of models the Bastywin app offers for download. The app reads it through
`https://ai.bastyon.mobi/api/v1/catalog/models` (the server mirrors this file every 10 minutes), so the
app keeps working even where GitHub is blocked.

## Changing the list

1. Edit the `CURATED` list in `build_catalog.py` (Hugging Face repo, file name per quantization, short
   English and Russian description, rank = quality order, `kv_gb_32k` = memory for a 32K context).
2. Run `python3 build_catalog.py` — it fetches exact sizes and SHA-256 checksums from Hugging Face.
3. Commit `models.json`. Contributors send pull requests; the owner merges.

Rules: GGUF only, Q4 or better (Q4_K_M default), single-file models.
