# Springbock on Hexagon NPU: roadmap

Target: Galaxy Fold (SM8850, Hexagon v81), Jetlink htp-whole, Springbock `833d8f965c5db6dc`.
Budget: 50 ms at 20 Hz. Harness: `jetlink-prof/` (jlbench on ORT 1.30 + QNN plugin 2.9.0 + QAIRT 2.53, phone dir `/data/local/tmp/jl130`).

## Where we are

| Build | Mean | p99 | Notes |
|---|---|---|---|
| Release 0.11.1, in-app | 34.7 ms | 37.4 | baseline |
| `htp-whole-fast-prep` (v10 + fp16 edges + shared mem), in-app | 28.5 ms | 30.5 | bit-identical to shipping htp-whole |
| harness: v10 / v10-f32 / **w8a16-f32**, `--shared`, 20 Hz, skin 47 °C | 25.9–26.7 / 23.9–24.5 / **17.2–18.2** | | lever 7, 2026-12-15 |

Accelerator time breakdown (v10 trace, ~30 ms): vision encoder 15.8, 2 temporal summarizers ~10, state_feat_q shift ~3 + ~2 host copies.

## The five levers

Status legend: ⬜ not started · 🟨 in progress · ✅ done · ❌ tried, no gain · ⛔ blocked

| # | Lever | Status | Expected | Result |
|---|---|---|---|---|
| 1 | Block-quantized weights (w8a16 / w4a16) on the encoder | ❌ | 5–10 ms if bandwidth-bound | MatMulNBits (fp16 activations) runs, but **slower**: int8 +7.2 ms, int4 +6.1 ms vs v10; int4 fails parity badly. See log. |
| 2 | State queue: ring buffer, no per-frame shift | ❌ | 3–5 ms (trace: ~1.2) | bit-identical to v10 (32/32 frames), but within ±0.3 ms of v10 in 8 interleaved pairs, paced and saturated |
| 3 | Per-op QNN profiling on the current runtime | ✅ | informs 1, 2, 4 | `jetlink-prof/tools/opprof.py`, traces in `jetlink-prof/prof130/`. Answered why q8nb is slow; showed that per-op sums mislead under fusion/overlap |
| 4 | Custom HVX op package for the summarizer attention | ⛔ | ? | needs the Hexagon SDK (QPM login, licence) + QAIRT SDK; ceiling is small: softmax ~1.4 ms and elementwise overlaps HMX (levers 2, 6) |
| 5 | Raw QNN on a context binary, no ORT | 🟨 | ~0.5–1 ms | ceiling measured: ORT adds ≤0.6 ms over QNN execute. Runner not built: needs the QAIRT SDK headers |
| 6 | Fold layer-scale γ into fc2 (found by profiling) | ❌ | ~3 ms per the trace | parity OK, wall time +0.3 ms: the Muls overlapped HMX |
| 7 | **w8a16: int8 weights + int16 QDQ activations** on the 60 stage 2–3 FC, fp32 body | ✅ | the FC weight streaming | **~17–19 ms vs v10 ~26–27 (−8.5 ms, −33 %)**; parity 5 narrow fails vs v10's 6. Calibrated on synthetic frames only |
| 7a | fp32 body alone (`to_fp32.py`, no quantization) | ✅ | — | **−2 to −3 ms** vs v10; parity same as v10 (6 narrow fails) |

Method: matched-heat A/B on the phone (interleaved runs, cool-down between pairs; the Fold reaches thermal SEVERE/CRITICAL after repeated benchmarks). Paced 20 Hz (`--period-ms 50`) unless noted. Any lever that changes numerics must pass `parity.py` + jetlink's `verify_parity.py`.

## Log

### 2026-12-15 21:40 — session start
- Existing per-op traces: `jetlink-prof/qnn_detailed.csv` (htp-whole), `v10_detailed.csv` (v10), both from the old 1.29/2.42 runtime.
- Lever 1, prepared variants `wq.py` → `prepared/{q8,q4}{dq,nb}` (vision encoder stages 2–3 Gemms):
  - `*dq` (DequantizeLinear → Gemm): **does not compile** on QNN plugin 2.9.0. "QNN EP does not support a standalone DQ op with per-channel quantization" (180 nodes). DQ→Gemm only fuses into a QDQ node unit when the activations are quantized too. Dead end with fp16 activations.
  - `*nb` (MatMulNBits): q8nb compiles with no CPU fallback (65 s). Context binaries for q8nb/q4nb now exist on the phone.
- ⚠️ Another session ("Foldable device over ADB") is benchmarking on the same phone at the same time. Timings are invalid until the phone is used by one session at a time.

### 2026-12-15 — lever 1 result (session "Foldable device over ADB", phone lock held)
- Variants from `jetlink-prof/wq.py`, vision encoder stages 2–3, 60 Gemms, 624 MB fp16 weights → 322 MB (int8) / 166 MB (int4), block 64, symmetric round-to-nearest, no calibration.
- QNN plugin 2.9.0 requirements for MatMulNBits on HTP, found by compiling with `--no-fallback`: input A must be 3-D (`[1,M,K]`; 2-D gives "Unsupported input A rank, expecting 3D shape"), and there must be no bias input ("Unsupported inputs g_idx or bias"). wq.py now Unsqueezes A, Squeezes the output and adds the bias with a separate Add. With that, q8nb, q4nb and q4nb + `enable_block_quant_weight_optimization=1` all compile fully onto the NPU. 8-bit MatMulNBits is accepted too (the docs only list 2/4).
- Timing, ORT 1.30 / QAIRT 2.53, `--shared`, paced 20 Hz, 300 runs, 2 interleaved rounds, skin 42→45 °C:

  | Variant | Round 1 | Round 2 |
  |---|---|---|
  | v10 (fp16) | 25.97 | 25.60 |
  | q8nb | 33.28 | 32.92 |
  | q4nb | 31.78 | 31.96 |
  | q4nb-opt | 31.98 | 31.77 |

  Consistent across rounds, so not heat drift: weight-only quantization through MatMulNBits is **6–7 ms slower** than fp16 Gemm/FullyConnected, despite reading half or a quarter of the weight bytes. Likely cause (not verified, needs a per-op trace of q8nb, which is lever 3's tooling): with fp16 activations, QNN's MatMulNBits path dequantizes the weights or converts activations per frame instead of streaming them into HMX. Blocked DQ → MatMul only gets the native BW_FLOAT_BLOCK kernel with int16 QDQ activations (onnxruntime-qnn PR #476).
- Parity (32 frames, `verify_parity.py` vs CPU reference): q8nb has 4 narrow slice fails (fp16 v10 has 6), so it's about the same as fp16. q4nb has 14 fails, lead off by up to 27, plan corr 0.988: unusable without calibrated quantization (GPTQ/AWQ, smaller blocks).
- Conclusion: no gain on this runtime with fp16 activations. What's left on lever 1 is **w8a16 with int16 QDQ activations** (calibration over real frames, AIMET or ORT QDQ tooling), which is the path Qualcomm's BQ kernels are built for. It's a much bigger change, with parity risk across the whole graph.


### 2026-12-15 21:45 — lever 3, old trace re-read (session "Qualcomm NPU ONNX runtime")
`jetlink-prof/tools/opprof.py v10_detailed.csv`: 59 executions, accelerator 24.7 ms median. By op kind:

| Op kind | ms | Note |
|---|---|---|
| Gemm (`val_*__reshape_out`, where FC time lands) | 4.55 | **all** the weight-heavy layers together |
| LayerNormalization | 4.26 | HVX, fp16 |
| Gelu | 3.84 | HVX |
| Mul | 3.11 | 36 of them are ConvNeXt layer-scale γ after fc2 |
| LN prescale Mul (`*__prescale`) | ~1.5 | Jetlink's fp16 overflow guard ahead of LN |
| Softmax (summarizers) | 1.29 | 8 × ~0.16 ms |
| MatMul (attention) | 1.20 | |
| Conv2d (dwconv/stem) | 1.06 | |
| state queue (slice_7 0.52, cat 0.34, slice_1 0.17, I/O) | ~1.2 | lever 2's whole budget |

~~The encoder is not weight-bandwidth-bound.~~ **Correction (see the 21:55 entry):** per-op-kind sums can't separate FC from elementwise. QNN fuses, and HVX work overlaps HMX, so FC time lands on `reshape_out`/`gelu`/LN. Use per-stage attribution, or A/B variants that change one thing.

### Lever 6 (new, from the trace): fold layer-scale γ into fc2
`jetlink-prof/tools/gfold.py`: Gemm(W,b) → Reshape → Transpose → Mul(γ) becomes Gemm(W·γ, b·γ) → Reshape → Transpose. All 36 fold.
- fp16 concern: W·γ pushes 0.3–7 % of each layer's weights into fp16 subnormals (γ down to 2e-6). The `--max-subnormal` guard would skip every layer, so I tested the full fold instead.
- Parity on the phone (`prepared/v10-gfold`, 32 frames): **same as v10**, the same 6 narrow slice fails with marginally better corr on most. The HTP doesn't appear to flush these to hurt.
- Timing (ORT 1.30/QAIRT 2.53, `--shared`, 300 runs, v10/gfold/gfold/v10 interleaved, phone charging, skin 45→47 °C):

  | | v10 | gfold |
  |---|---|---|
  | paced r1 | 25.79 / 25.55 | 26.31 / 26.91 |
  | paced r2 | 26.24 / 26.46 | 26.30 / 26.62 |
  | saturated r1 | 24.60 / 25.85 | 25.29 / 25.77 |
  | saturated r2 | 26.44 / 26.12 | 26.62 / 26.99 |

  **❌ No gain**, if anything 0.3 ms worse. The detailed trace shows Mul falling 3.0 → 0.6 ms, but gelu/LN/FC rise by about as much: those Muls were running in HVX slots that overlap HMX FC work, so they weren't on the critical path.

### 2026-12-15 21:55 — lever 3 on the current runtime (ORT 1.30 / QAIRT 2.53)
Detailed traces, 30 paced runs each: `jetlink-prof/prof130/prof_{v10,gfold,q8nb}.csv`.
- Accelerator: v10 24.85 ms, gfold 24.51, q8nb 31.67.
- **q8nb (lever 1's open question):** `val_*__gemm__nbits` 10.8 ms + the separate bias `Add`s 10.5 ms, vs v10's fused FC (`reshape_out` + `val_gemm`) ~3.5 ms. MatMulNBits + Add lowers to a slow path, probably per-frame dequant to fp16, with the Add absorbing the wait. It isn't streaming int8 into HMX.
- The cycle counters can't be compared across runs (q8nb reports 8563 cycles/µs, v10 3472, gfold 3128). Compare accelerator µs only.
- Per-op-kind sums put FC time into `reshape_out`/`gelu`/LN and count HVX work that overlaps HMX. They overstate what removing an elementwise op saves (lever 6 shows this). For attribution, A/B the variants.

### 2026-12-15 22:10 — lever 2: ring buffer
- `jetlink-prof/tools/ring.py` → `prepared/v10-ring`: `state_img_q` and `state_feat_q` become rings read through `Gather` with host-supplied `img_idx[5]`/`feat_idx[32]`. `new_img` leaves the interface (the host writes it into the oldest slot before the run). The graph returns only `new_feat [1,1,16384]` (the host writes it into the oldest row after), so 8 MB less output per frame. Compiles with no fallback.
- `harness/jlbench.c` (built as `/data/local/tmp/jl130/jlbench2`) detects ring graphs and keeps the rings in both feed and timing mode.
- Parity: **32/32 frames bit-identical** to v10.
- Timing (300 runs, v10/ring/ring/v10, 2 rounds each, paced and saturated, skin 47 °C CRITICAL while charging): v10 26.27–27.21, ring 26.32–27.23. **❌ No gain.** Like the γ-Muls, the shift ops ran in the shadow of other work.

### 2026-12-15 22:15 — lever 5: what ORT costs on top of QNN
v10, `--shared`, 150 runs, QNN basic profile (`prof130/basic_p{50,0}.csv`):

| | paced | saturated |
|---|---|---|
| jlbench wall p50 (with basic profiling) | 27.68 | 27.74 |
| QNN (execute), host side | 27.05 | 27.09 |
| RPC (execute) | 26.94 | 26.97 |
| Accelerator (execute) | 26.27 | 26.54 |

- ORT's own share (wall − QNN execute) is **≈0.6 ms**, and that includes the profiler's overhead. FastRPC + QNN host (≈0.8 ms) stays with a raw QNN runner too.
- A raw QNN runner (`QnnContext_createFromBinary` on the context binary ORT already writes, `QnnGraph_execute` on rpcmem tensors) needs `QnnInterface.h` etc. from the QAIRT SDK, which isn't on this machine. Ceiling ~0.6 ms (2 %).

### Lever 4
Blocked on the SDKs: QNN HTP op packages are built with `hexagon-clang` from the Hexagon SDK (Qualcomm Package Manager login + licence) plus the QAIRT op-package generator. The profile also shrinks the case: the summarizer softmax is ~1.4 ms in total, and levers 2 and 6 showed that removing HVX elementwise work saves almost nothing while HMX FC dominates the critical path.

### Where this leaves the 25–27 ms
Four "free" graph changes (γ-fold, ring, the earlier q_norm fold and single-head split) each removed real NPU work and none moved wall time. The critical path is the vision encoder's FC/HMX + weight streaming (≥7–8 ms of DRAM reads at ~80 GB/s for 624 MB fp16, per the other session). The only lever that attacks it directly is fewer weight bytes through a **native** kernel: w8a16 with int16 QDQ activations (calibrated), the path QNN's block-quant FC kernels are built for. That's the next experiment worth running.

## Lever 7: w8a16 (int8 weights, int16 QDQ activations), started 2026-12-15 22:25
Plan: QDQ "islands" around the 60 stage 2–3 FC layers (`tools/w8a16.py`): uint16 per-tensor Q→DQ on each Gemm's input and output, int8 symmetric per-channel weight DQ, int32 bias. The rest stays fp16. Calibration: activation min/max from the prepared graph on host CPU, synthetic frames **seed 1**; parity on seed 0 as before, so calibration and evaluation don't overlap. ⚠️ No real drive frames on this machine: recalibrate on real frames before shipping.

### 2026-12-15 22:40 — lever 7 findings so far
Tools: `jetlink-prof/tools/w8a16.py` (calibrate + insert islands), `tools/to_fp32.py` (fp16 body → fp32 body with fp16 I/O casts), `tools/cpucmp.py` (host-CPU output drift).
- **fp16-typed QDQ** (Q/DQ scales in fp16, inside the fp16 graph): compiles, runs at ~16 ms, but **numerically garbage** on HTP. Even one layer drops output corr to 0.99, and all 60 to ~0.0. Host CPU can't check this form either: ORT CPU evaluates the fp16 Q in fp16 (~660 u16 steps of error at zero-points ~40 k).
- **fp32 islands inside the fp16 graph** (Cast fp16→fp32 → Q → DQ → Gemm → Q → DQ → Cast): **crashes the DSP** at execute (`QNN_COMMON_ERROR_SYSTEM_COMMUNICATION_FATAL`), with int32 or float bias alike.
- **fp32 body** (whole graph fp32, fp16 I/O casts at the edges; with `enable_htp_fp16_precision` the float ops still run fp16) + standard fp32 QDQ islands: **works**.
  - One layer: corr 0.999998 vs v10 on the phone.
  - All 60 (stage 2–3 FC, 624 MB fp16 → ~312 MB int8, int32 bias with per-channel weight-scale floor so the bias fits ±2³⁰, calibration on seed-1 synthetic frames, 5 % range margin): **parity 5 narrow slice fails vs v10's 6**. Worse on lane_lines/road_edges (corr 0.9984/0.9988 vs 0.9995/0.9996), better on pose/meta.
  - First runs: w8a16-f32 ~15.2 ms; the **fp32-body control v10-f32 alone ~20.6 ms** vs v10 ~25.5. A/B running.

### 2026-12-15 23:00 — lever 7 result
Interleaved (v10, v10f32, w8f32, w8f32, v10f32, v10), 300 runs each, 2 rounds, ORT 1.30 / QAIRT 2.53, `--shared`, phone charging at skin 47 °C (status 4). Log: `jetlink-prof/w8_ab.log`.

| mean ms | v10 | v10-f32 | w8a16-f32 |
|---|---|---|---|
| paced r1 | 25.95 / 26.61 | 23.85 / 23.98 | **17.16 / 17.84** |
| paced r2 | 26.39 / 26.70 | 24.32 / 24.50 | **17.94 / 18.22** |
| saturated r1 | 26.30 / 26.92 | 24.26 / 24.31 | **17.08 / 17.95** |
| saturated r2 | 27.24 / 28.80 | 25.51 / 25.91 | **18.64 / 19.24** |

- **w8a16-f32: −8.5 ms (−33 %) vs v10**, consistent across rounds and pacing. It's the first lever to move the critical path, which confirms the FC weight streaming is the bottleneck. Parity: 5 narrow fails (v10: 6).
- **v10-f32 (fp32-declared body, no quantization): −2 to −3 ms** vs the fp16-declared v10, with the same parity class (6 narrow fails, not bit-identical). Worth taking on its own. Why an fp32-declared graph under `enable_htp_fp16_precision` beats an fp16-declared one is unexplored; QNN probably picks different internal layouts/converts.
- Context binaries on the phone: `/data/local/tmp/jl130/{w8f32,v10f32}/model_ctx.onnx`.

**Before this can ship:**
1. **Recalibrate on real drive frames.** Calibration used synthetic frames (seed 1), and parity is judged on synthetic frames (seed 0). Real road statistics could clip the u16 ranges differently.
2. Parity on real frames against the CPU reference, plus a closed-loop/replay check. lane_lines and road_edges lose a little correlation (0.9995 → 0.9984).
3. Port to Jetlink's preparation (`CoreMLPreparation.swift`/`ONNXPreparer`). It currently emits the fp16 graph; it needs an fp32-body option plus a calibrated QDQ pass, or ships a pre-quantized artifact. Compile time on the phone was 22 s (vs ~37 s for v10).
4. p99 has occasional ~25 ms spikes at 47 °C. Check this in-app, cooler.

Next levers on top of w8a16: extend the islands (stage 0–1 FC, summarizer attention/MatMul) and try int4 LPBQ weights (`enable_block_quant_weight_optimization`, needs int4 symmetric block weights with int16 activations).

## Parity (verify_parity fails on every NPU variant), session "Foldable device over ADB"

### 2026-12-15 — root cause: HTP's fused tanh-Gelu
- Prepared fp16 v10 on the host CPU vs raw ONNX (32-frame stateful loop): **OK**, near bit-exact (`jetlink-prof/parity/cpu-v10`). The preparation is not the cause; the NPU's arithmetic is.
- Op-affinity bisect on the phone (`--opt op_affinity=<json>` pins one op type to CPU, fallback allowed; data in `parity/aff-*`):

  | pinned to CPU | parity |
  |---|---|
  | none (v10) | 6 fails |
  | LayerNormalization | 6 |
  | Softmax | 6 |
  | MatMul | 4 |
  | **Gelu** | **OK** |

- Fix on the NPU, `jetlink-prof/gelu.py`: write each Gelu out so QNN's GELU fusion doesn't match it (ends in Add(0.5) rather than Add(1); the tanh form computes x·(1+0.044715x²)). Springbock has 36 erf Gelu and 20 tanh Gelu (`node_gelu_36`…).
  - erf only (`v10-erf`): outputs *identical* to v10, still 6 fails. The erf Gelus aren't the problem (or QNN still fuses that form).
  - **all 56 (`v10-gelu`): 1 fail left, `meta` 0.998916 on one frame (gate 0.999).** Every pooled slice passes. Worst columns go from 0.998 to 0.9990–0.9997. Compiles with no fallback. Time ~+1 ms vs v10 (interleaved: v10 26.3/28.2, v10-gelu 29.1/28.7, v10-erf 27.0/27.4; skin 38→45 °C).
- Next: tanh-only variant (likely most of the fix at less cost), then the leftover `meta` frame (bisect hinted MatMul, so try the summarizer attention MatMuls), then apply to v10-f32 and w8a16-f32.


### 2026-12-15 23:00 — w8a16 ported into the app (`htp-w8a16`, "NPU (int8)")
Branch `htp-whole-fast-prep` (uncommitted), in `jetlink/`:
- `JetlinkONNX/W8A16.swift` (new): `W8A16Calibration`, `Patches.w8a16Islands` (QDQ islands with an int8 weight recipe and an int32 bias, the weight-scale floor keeping the bias within ±2³⁰), `Patches.bodyAsFP32` (fp16 weights widened as recipes, fp16 edges behind Casts), `raiseOpset` (21).
- `JetlinkONNX/W8A16Tables.swift` (new, generated by `jetlink-prof/tools/w8a16.py --emit-swift`): Springbock's 60 islands, calibrated on the fp32-body graph over 24 synthetic frames.
- `OnnxModel.swift`/`Protobuf.swift`/`CoreMLPreparation.swift`: `Tensor.Data.quantized(QuantizeInt8)` written a band of channels at a time by `PartWriter.quantize` (no weight held in memory); opsets can be re-encoded; prepare step 7b.
- `JetlinkORT/OrtBackend.swift`: profile `htp-w8a16` (whole graph on QNN HTP, shared memory, prepareVersion 11). Building it for a model without a table fails with "choose the NPU instead". `ONNXPreparer` passes the calibration through.
- Android `Settings.kt`: `Processor.NpuInt8` "NPU (int8)" → `htp-w8a16`, offered on a Snapdragon.
- Tests: `W8A16Tests` (4 new: islands, int8/int32 values against a hand reference, refusal of a mismatched table, the Springbock table), `OrtBackendTests` updated, `ProcessorTest` updated. All pass; the remaining Linux failures are the known missing `libonnxruntime.so`.

**Verification:** `jlprep … htp-w8a16` (Swift, off the phone) writes a file **byte-identical** to the Python `prepared/w8a16-f32/model.onnx` that passed phone parity (5 narrow fails vs v10's 6). On-phone preparation took about 10 s, plus about 25 s of QNN compile.

**In-app, Fold (SM8850), 1-minute benchmark at 20 Hz, same APK, phone charging:**

| Processor | Mean | P99 | Max | > 35 ms | skin at start |
|---|---|---|---|---|---|
| NPU (int8), `htp-w8a16` | **21.1** | 23.7 | 30.4 | 0 | 37.9 °C |
| NPU, `htp-whole` | 30.8 | 38.6 | 43.2 | 18 | ~40 °C |
| NPU (int8), rerun | **21.7** | 25.8 | 31.4 | 0 | 39.9 °C |

**−9.4 ms mean (−30 %), p99 −13 ms, no frames over 35 ms.** (htp-whole's 30.8 is slower than the earlier 28.5 in-app at a cooler start.)

Still open before making it a default: real-frame calibration + parity (the other session's recording feature), and folding in the tanh-Gelu parity fix (`jetlink-prof/gelu.py`) ahead of the islands.

### 2026-12-15 — tanh-only Gelu rewrite, on v10 and w8a16-f32
- `gelu.py --kinds tanh` (20 tanh Gelu; fp32 constants automatically in fp32 bodies). The all-Gelu rewrite on w8a16-f32 (`w8f32-gelu`) does **not** compile without fallback (Erf in the fp32 body), but tanh-only is enough.
- Parity, 32 frames vs CPU reference (`jetlink-prof/parity/ph-*`):

  | variant | parity |
  |---|---|
  | v10 | 6 fails |
  | **v10-tanh** | **1: meta 0.998916 on one frame** (same as all-Gelu v10-gelu) |
  | w8a16-f32 (`w8f32`) | 5: lane_lines/road_edges/meta on one frame each, lead + plan pooled |
  | **w8f32-tanh** | **3, all single-frame: meta 0.997581, lane_lines 0.998582, road_edges 0.998681**; every pooled slice passes |

- Time, interleaved, 300 runs × 2, skin 38→42 °C: w8f32 18.75/19.82, **w8f32-tanh 20.99/20.02**, v10 28.52/29.33, v10-tanh 30.23/31.26 ms. The rewrite costs ~1–2 ms.
- Left to do: (1) the meta single-frame miss appears in every variant even with Gelu written out: still fp16 error in the tanh path (Gelu pinned to CPU passes fully). Next try: tanh-Gelu as x·sigmoid(1.5958·x·(1+0.044715x²)), since HTP's Sigmoid LUT may be tighter than Tanh. (2) w8a16's extra single-frame misses on lane_lines/road_edges are quantization error, with calibration on synthetic frames. Real-frame calibration, or keeping the most sensitive islands fp16, should close them.
- Sigmoid form (`gelu.py --kinds tanh --tanh-form sigmoid`, x·sigmoid(2u)): **no better.** v10-sig 2 fails (meta one frame + lane_lines pooled), w8f32-sig the same 3 single-frame misses as w8f32-tanh. Keep the tanh form.


### 2026-12-15 23:10 — tanh-Gelu fix folded into `htp-w8a16` (prepareVersion 12)
- `Patches.tanhGeluWrittenOut` (W8A16.swift) runs after `bodyAsFP32`: the 20 `approximate="tanh"` Gelus written out as Mul/Add/Tanh with shared fp32 constants (`gelu_c_0..3`). The erf Gelus are left alone. Unit test `onlyTanhGelusAreWrittenOut`.
- Swift `jlprep htp-w8a16` output is **byte-identical** to the other session's `prepared/w8f32-tanh` (parity: 3 single-frame fails, every pooled slice passes).
- In-app, 1 minute at 20 Hz, skin 42 °C: **mean 21.9, p99 25.2, max 31.5, 0 over 35 ms** (before the fix: 21.1 / 21.7 at 38–40 °C).

### 2026-12-15 23:30 — real-frame calibration path ready
- The other session's frame recorder (Settings › Developer › Record Frames, uncommitted on top of 6c727d9) saves bursts to `/sdcard/Android/data/io.zoompilot.jetlink.android/files/recordings/burst-<UTC>/`. `jetlink-prof/rec2parity.py` converts a burst to verify_parity's layout.
- `tools/w8a16.py --frames DIR [DIR ...] [--warmup K]` calibrates on those: each DIR is one sequence with state from zero, K frames per sequence run unmeasured to fill the queues, and a spec.json for another model is refused. The synthetic default reproduces the committed table and model byte for byte. Tested on `parity/rec-test` + `parity/rec-test32` (224 measured frames).
- After a drive with Record Frames on:
  ```
  rec2parity.py BURST parity/drive-N --onnx RAW --prepared PREPARED     # per burst
  w8a16.py prepared/v10-f32/model.onnx prepared/w8a16-real/model.onnx --onnx RAW \
      --frames parity/drive-* --warmup 8 --sha256 833d8f96…6432 \
      --emit-swift ../jetlink/JetlinkKit/Sources/JetlinkONNX/W8A16Tables.swift
  ```
  then real-frame parity on held-out bursts, and rebuild the APK.
