# Route-conditioned driving: prior work (collected 2026-12-09)

## 1. Univ. of Oklahoma, SAE 2026-01-0032 — closest to our plan
"Navigation Integrated End-To-End Path Planning Development and Vehicle Testing"
Wang, Li, Hajnorouzali, Burch, Li, Tan, Arjmanzdadeh, Xu (Univ. of Oklahoma). WCX Detroit, Apr 2026.
https://saemobilus.sae.org/papers/navigation-integrated-end-end-path-planning-development-vehicle-testing-2026-01-0032
DOI https://doi.org/10.4271/2026-01-0032 — full text not found openly (no arXiv copy).

From the abstract (paraphrased):
- Built on an openpilot open-source model; adds a navigation branch.
- Nav branch encodes: route polyline geometry, distance to next maneuver, high-level instruction.
- Merged with the path-plan branch via residual blocks + feed-forward layers; minimal extra params;
  original openpilot tasks unchanged (i.e. adapter-style).
- Trained on urban intersection scenes; tested on comma 3X in a 2025 Nissan Leaf.
- Reports lower path-planning error vs stock openpilot (vs human driver). Numbers not seen.
TODO: buy/obtain full text, or email authors (Bin Xu's group, OU).

## 2. comma's own Navigate on openpilot (NOO)
- 2022-12-21 Taco Bell post (prototype, branch taco2): nav model = 8-bit quantized EfficientNet-B0 on DSP,
  takes rendered map image with route, outputs a vector into the policy ("like desire, much richer").
  Lane changes near exits were heuristic and "not robust". https://blog.comma.ai/taco-bell/
- 0.9.4 (2023-07-27): shipped in Experimental mode. mapsd renders 256x256 map (roads white, route gray),
  navmodeld compresses to "a few hundred numbers" -> driving model.
  Training: hindsight routes — found the exact route driven in each clip, rendered maps from it.
  https://blog.comma.ai/094release/
- 0.9.5 (2023-11-17): added navigation instructions as an extra model input (RELEASES.md).
- 0.9.7 (2024-06-13): removed "temporarily": "the driving model's ability to execute the maneuvers required to
  follow navigation was limited, which made the experience unreliable"; also to reduce training-stack complexity.
  https://blog.comma.ai/097release/
- 0.9.8 .. 0.11.x: no nav-in-model in RELEASES.md. Current models (incl. Cheddar) take no nav input.

## 3. KIT/BMW, arXiv 2512.10660 — "Closing the Navigation Compliance Gap in End-to-end Autonomous Driving"
https://arxiv.org/abs/2512.10660 (CC BY 4.0), project https://hanfeng-wu.github.io/closing/
- Finding: trajectory-scoring planners ignore >30% of alternative nav commands at intersections.
- NaviHydra: BEV encoder; nav command (L/straight/R) embedding fused via Squeeze-and-Excitation into BEV tokens
  and added to each trajectory feature; transformer scorer with a NAVI (compliance) head.
- New metrics: NAVI (compliance), CM (controllability); NavControl dataset 14,918 scenarios.
- Imitation + distillation of simulator sub-scores; 8xA100. Multi-camera/LiDAR — not directly portable to comma.
- Useful lesson: explicitly score/penalise nav non-compliance, and test with *alternative* commands at the same scene.

## Takeaways for our adapter plan
- OU paper validates: openpilot model + small nav branch (polyline + distance + instruction) fused late via
  residual/FF layers, original tasks untouched, comma 3X hardware.
- comma's failure was maneuver execution, not representation -> evaluate on intersections, use world-model-era base.
- KIT/BMW: build a counterfactual eval: same intersection clip, different route -> did the plan follow it?
