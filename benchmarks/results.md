# Benchmark Results — M3 MacBook Air (16 GB / 10-core GPU, fanless)

## Round 1: Runtime, Resolution & Upscaler (`b2`–`b15`)

| Test | Key Configuration | `footprint` | `Owned Gfx` | `IOAccel` | `Video Usage` | `CPU` | `Free RAM` | `Swap Δ` | `FPS` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `b2` | D3DMetal 3.0, `1710×1112`, FSR Perf | 12 GB | 4,799 MB | 2,065 MB | 2,564 MB* | 481% | 21% | +1,222 MB | 53.8 |
| `b3` | D3DMetal 3.0 + `-reduced_texture_heap` | 12 GB | 4,551 MB | 2,063 MB | 2,308 MB* | 443% | 20% | +425 MB | 55.3 |
| `b4` | GPTK 4.0b4 (`D3DM_MTL4=0`) + `-reduced_texture_heap` | 10 GB | 3,448 MB | 1,826 MB | 3,895 MB | 286% | 36% | -192 MB | 46.6 |
| `b7` | 4.0b4 + `1280×832` + FSR Perf + stacked flags | 10 GB | 3,438 MB | 1,855 MB | 4,955 MB | 337% | 31% | -24 MB | 53.9 |
| `b8` | Same as `b7`, DirectStorage ON | 11 GB | 3,708 MB | 2,298 MB | 5,657 MB | 382% | 21% | +22 MB | 52.5 |
| `b9` | Same as `b7`, `-max_job_threads 4`, `WS=2048` | 11 GB | 3,663 MB | 1,883 MB | 5,210 MB | 391% | 26% | -8 MB | 54.7 |
| `b10` | 4.0b4 + `1280×832` + DLSS (MetalFX) Perf + flags | 10 GB | 3,440 MB | 1,889 MB | 5,077 MB | 339% | 31% | 0 MB | 53.6 |
| `b12` | Same as `b10`, `1710×1112` | 11 GB | 3,900 MB | 2,235 MB | 6,016 MB | 428% | 20% | +105 MB | 50.0 → 30.8 |
| `b13` | Same as `b10` (140s sustained) | 10–11 GB | 3,632 MB | 1,911 MB | 5,397 MB | 423% | 26% | -32 MB | 57.6 → 41.7 |
| `b14` | Same as `b13`, FSR Frame Gen ON | 10 GB | 3,448 MB | 2,027 MB | 5,323 MB | 613% | 28% | -16 MB | 32.0 → 28.3 |
| `b15` | Same as `b13`, DLSS Quality + Aniso 4x | 11 GB | 3,702 MB | 2,017 MB | 5,572 MB | 468% | 23% | -24 MB | 54.8 → 28.0 |

*\*D3DMetal 3.0 under-reports `Video Usage` in game logs; macOS `footprint` showed D3DMetal 4.0b4 uses 2.0 GB less physical RAM.*

## Round 2: Deep M3 Tuning Sweep (`t0`–`t13`)

Baseline: `1280×832`, DLSS (MetalFX) Balanced, Anisotropic 8x, `ExclusiveFullscreen=0`.

| Test | Change vs `t0_baseline` | `footprint` | `Video Usage` (MB) | `CPU` | `Free RAM` | `Swap` (post) | In-Game `FPS` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `t0_baseline` | 6 threads, `Bloom/LensFlares/ScreenFX=1`, `Hair/LOD=1` | 10 GB | 5,284 → 5,205 | 363.6% | 27% | 1,232 MB | 54.6 → 44.0 |
| `t1_no_dma_engine` | `+ -no_dma_engine` | 11 GB | 5,720 → 5,609 | 459.0% | 21% | 1,415 MB | 55.5 → 35.0 |
| `t2_threads_8` | `-max_job_threads 8` | 11 GB | 5,592 → 5,583 | 403.1% | 21% | 1,733 MB | 54.0 → 40.3 |
| `t3_threads_5` | `-max_job_threads 5` | 10 GB | 5,306 → 5,226 | 324.7% | 32% | 1,725 MB | 54.3 → 42.3 |
| `t4_async_compute` | `AsyncCompute = 1` | 11 GB | 5,687 → 5,576 | 436.5% | 23% | 1,701 MB | 54.7 → 31.7 |
| `t5_ultra_low_reg` | `LOD/Hair/Bloom/LensFlares/ScreenEffects=0`, `-no_bloom`, `-disablesteamoverlay` | 11 GB | 5,467 → 5,423 | 399.9% | 22% | 1,589 MB | 54.8 → 51.9 |
| `t6_min_lod_1` | `D3DM_MIN_LOD_CLAMP=1` | 10 GB | 5,046 → 5,205 | 374.6% | 31% | 1,581 MB | 52.5 → 35.0 |
| `t7_lod_bias_1` | `D3DM_LOD_BIAS=1` | 11 GB | 5,471 → 5,586 | 415.7% | 21% | 1,642 MB | 55.0 → 29.2 |
| `t8_drs30_vsync` | `-allowDRSVsync` + `DynamicResolutionTargetFPS=30` | 11 GB | 5,393 → 5,683 | 343.5% | 20% | 1,626 MB | 50.4 → 31.0 |
| `t9_hide_upscalers` | Hide unused `libxess`, `nvngx_dlssd`, `NRD`, `nvngx_dlssg` | 10 GB | 5,061 → 5,207 | 327.7% | 31% | 1,610 MB | 53.8 → 31.4 |
| `t10_proc_ws_3072` | `ProcessWorkingSetSize = 3072` | 11 GB | 5,461 → 5,579 | 428.7% | 22% | 1,594 MB | 54.0 → 28.3 |
| `t11_combo_6t` | `t5` + `t9`, 6 threads | 11 GB | 5,467 → 5,423 | 387.2% | 25% | 1,570 MB | 57.2 → 48.2 |
| **`t12_combo_5t`** | **`t5` + `t9` + 5 threads (final)** | **10 GB** | **5,091** | **362.2%** | **27%** | **1,418 MB** | **50.2**\* |
| `t13_base_recheck` | Fresh baseline re-run | 11 GB | 5,405 → 5,587 | 482.3% | 21% | 1,578 MB | 51.3 → 31.0 |

*\*Only `t12`'s in-game sample (`50.2 FPS` / `5,091 MB`) is shown; its earlier sample (`67.8 FPS` / `3,741 MB`) occurred right before `Loading Slot 1`.*

## Real Gameplay & Power Sessions

| Date / Session | Power Source | Duration | `FPS` avg (min–max) | `<30 FPS` | `VRAM` (MB) | `SystemLoad` avg / max | `BatteryPower` avg / SoC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Pre-tune (`Dec 30 19:00`) | 20W USB-C | 63m 12s | 36.2 (21.3–55.2) | 22/62 | 5,481–6,569 | 19.07 W / 30.95 W | -2.40 W (`AC-Drain`) |
| Pre-tune (`Dec 30 21:31`) | Battery | 6m 40s | 37.9 (26.9–61.2) | 2/6 | 5,755–6,075 | 20.23 W / 29.62 W | -20.23 W (100% → 96%) |
| Post-tune (`Dec 30 22:21`) | 20W USB-C | 6m 20s | 40.1 (30.3–56.9) | 0/6 | 5,467–6,014 | 18.69 W / 28.38 W | -0.01 W (73% → 73%) |
| Post-tune (`Dec 31 11:04`) | Battery | 20m 10s | 35.7 (26.0–57.7) | 5/20 | 5,368–6,429 | 21.11 W / 29.84 W | -21.11 W (65% → 47%) |
| Post-tune (`Dec 31 14:30`) | Battery | 37m 46s | 35.6 (22.7–54.1) | 12/37 | 5,458–6,413 | 21.02 W / 31.03 W | -21.02 W (43% → 9%) |
| Post-tune (`Dec 31 22:32`) | **35W USB-C** | 34m 37s | 32.7 (22.1–51.4) | 13/34 | 5,430–6,602 | 21.58 W / 32.03 W | **-0.04 W** (100% → 100%) |

Zero thermal warnings were recorded across every session.
