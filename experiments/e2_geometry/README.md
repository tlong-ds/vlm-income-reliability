# E2 — geometry (secondary analysis)

Image separability, text-anchor geometry and image–text alignment on the source; compare the added
value against baselines (accuracy, class frequency, source confidence). E2 has not been
tested on the E1 cohort. The Gate A geometry runs used GeoDE thresholds and image-level CIs, so they
are not evidence either way; do not use E2 as the default novelty (proposal v3 §6).

Status: not started. Reuse the embeddings of the E1 runs (`load_run(...).image_emb`, `text_emb`);
no model needs to run again.
