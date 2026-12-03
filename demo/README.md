# Demo: threshold transfer across household income

Open [`index.html`](index.html) in a browser; it works offline and needs no server or model.

Pick a model and a rule on the L4 calibration households (answer on a share of photos, or allow at
most a share of errors). The page chooses the MSP threshold on L4-calib, freezes it and shows, for
L4-test, L3, L2 and L1:

- coverage and selective risk, with bars for correct answers, wrong answers and deferred photos;
- the risk–coverage curves of L4-test and L1, with the point where the threshold lands;
- example photos (the paper's Fig. 1 pairs and CLIP's most confident L1 errors), each marked as
  answered correctly, answered wrongly or deferred.

The page carries the MSP and correctness of every L4-calib and evaluation photo from the released E1
runs, and computes thresholds with the rules of `src/vlm_probe/reliability.py`. Its three preset rules
give the thresholds and the coverage and risk of Table III of the paper.

Rebuild (needs the audit preview images, which are not in git):

```bash
uv run --locked python demo/build_demo.py --previews outputs/e1-audit/draft2/reviewer_pack/images
```

Photos: Gapminder Dollar Street via MLCommons, CC BY-SA 4.0.
