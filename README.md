# Marvel's Spider-Man 2 on a Fanless Mac

Benchmark-proven configuration, launch scripts, and power telemetry tooling for running **Marvel's Spider-Man 2** smoothly on an **M3 MacBook Air (16 GB RAM / 10-core GPU, fanless)** via **CrossOver Preview** + **GPTK 4.0 beta 4 (D3DMetal)** + **`SpiderMan2Fix` v1.0.2**.

> **Disclaimer:** This repo contains only configuration snippets, documentation, and lightweight scripts. It does **not** include any game files, DLLs, shaders, or save files.

## TL;DR Results

- **Sustained FPS:** ~`33–40 FPS` avg (`22–57 FPS` range depending on area & thermal soak)
- **Physical memory (`footprint`):** **`10 GB`** (down from `12+ GB` / SSD swap thrashing)
- **VRAM (`Video Usage`):** **`5.1–6.6 GB`** (stable across 30–60+ min sessions)
- **Power draw:** **`~18.7–21.6 W`** avg full-system load (`28–34 W` peaks) — **no thermal warnings**
- **T-pose / missing head / boot flickering:** Fixed

## Tested Hardware & Software

| Component | Tested Version |
| --- | --- |
| Mac | M3 MacBook Air (16 GB / 512 GB, 10-core GPU, fanless) |
| macOS | macOS 27.3 |
| CrossOver | CrossOver Preview `27.0.0.41073` |
| Translation | Apple Game Porting Toolkit **4.0 beta 4** (`D3DMetal`, `D3DM_MTL4=0`) |
| Fix | [`macprotips/SpiderMan2Fix`](https://github.com/macprotips/SpiderMan2Fix) **v1.0.2 / PR #1** (`d3d12.dll` writable-vtable fix + 4 rebuilt DXIL shaders) |
| Game | *Marvel's Spider-Man 2* PC (`v1.130.1.0`, build `679b8cd0-0ce54000`) |

## What's Inside

- [`configs/cxbottle-env.conf`](configs/cxbottle-env.conf) — `[EnvironmentVariables]` snippet for your CrossOver bottle's `cxbottle.conf`
- [`configs/spiderman2-graphics.reg`](configs/spiderman2-graphics.reg) — clean registry snippet (`Graphics`, `ShowLauncher`, and `d3d12` override)
- [`scripts/Launch Spider-Man 2.command`](scripts/Launch%20Spider-Man%202.command) — optimized launcher with automatic background power logging
- [`scripts/log_power.py`](scripts/log_power.py) — zero-`sudo` power draw logger (`AppleSmartBattery` + `pmset -g therm`)
- [`scripts/toggle-unused-dlls.sh`](scripts/toggle-unused-dlls.sh) — reversible helper to disable/restore DirectStorage and unused upscaler/RT DLLs
- [`benchmarks/results.md`](benchmarks/results.md) — full Round 1 (`b2`–`b15`), Round 2 (`t0`–`t13`), and real play-session telemetry

## Setup Steps

1. **Create a CrossOver bottle** (`win10_64`, named `Spider-Man 2`) and install the Microsoft **Visual C++ 2015–2022 Redistributable (x64)**.
2. **Upgrade to GPTK 4.0 beta 4** inside `CrossOver Preview.app/Contents/SharedSupport/CrossOver/lib/apple_gptk` (back up the original folder first).
   - Rename `nvngx-on-metalfx.{so,dll}` → `nvngx.{so,dll}` (keep compatibility symlinks) and copy `nvngx.dll` + `nvapi64.dll` into `drive_c/windows/system32/`.
3. **Apply `cxbottle.conf` env vars** from [`configs/cxbottle-env.conf`](configs/cxbottle-env.conf):
   - **`"D3DM_MTL4" = "0"` is critical on macOS 27+** — Metal 4 defaults to ON even when unset and causes severe boot flickering.
4. **Apply the T-pose & missing head fix** from [`macprotips/SpiderMan2Fix`](https://github.com/macprotips/SpiderMan2Fix) (build the 4 shaders from your own `Spider-Man2.exe` and use **v1.0.2 / PR #1** so `d3d12.dll` hooks read-only D3DMetal vtables).
   - Confirm `sm2fix.log` reports all 4 shaders `ok` plus `1` wide view and `1` wide UAV created as raw.
5. **Import [`configs/spiderman2-graphics.reg`](configs/spiderman2-graphics.reg)** into the bottle (with Wine stopped). Key highlights:
   - `1280×832` (exact native M3 Air aspect), borderless fullscreen (`ExclusiveFullscreen=0`)
   - **DLSS (MetalFX) Balanced** (`742×483` internal), **Anisotropic 8x**, `TextureQuality=Low`
   - `LevelOfDetail=Lowest`, `HairQuality=Lowest`, `ShadowQuality=Lowest`, `ParticleLighting=Lowest`
   - `Bloom=Off`, `LensFlares=Off`, `ScreenEffects=Off`, `RT/HDR/DoF/SSR/AO/Reflex/AsyncCompute/FrameGen=Off`
   - `"d3d12"="native,builtin"` DLL override
6. **Disable DirectStorage & unused upscaler/RT DLLs (reversible):**
   ```zsh
   ./scripts/toggle-unused-dlls.sh "/path/to/Marvel's Spider-Man 2 Game Files" off
   ```
   This renames `dstorage.dll`, `dstoragecore.dll` (`.sm2fix-off`) and `libxess.dll`, `nvngx_dlssd.dll`, `NRD.dll`, `nvngx_dlssg.dll` (`.m3tune-off`). Pass `on` to restore.
7. **Launch via [`scripts/Launch Spider-Man 2.command`](scripts/Launch%20Spider-Man%202.command)** (edit `GAME_ROOT` / `GAME_DIR` at the top if your install path differs).
   - Uses `-nolauncher -reduced_texture_heap -enable_low_res_collision -max_job_threads 5 -no_bloom -disablesteamoverlay`.
   - Logs full-system wattage to `~/Documents/Marvel's Spider-Man 2/power_draw.log` with no `sudo`.

## Key Findings

- **GPTK 4.0b4 (`D3DM_MTL4=0`) vs 3.0:** `-2.0 GB` real `footprint`, `-35%` CPU, `-617 MB` swap, `+16%` free RAM.
- **Disabling DirectStorage:** `-1.0 GB` `footprint`, `-702 MB` VRAM, `-45%` CPU, `+10%` free RAM.
- **`-max_job_threads 5`** beat `4`, `6`, and `8` on the M3's 4P+4E cores — leaves 3 cores free for D3DMetal/Metal/audio/macOS and reduces fanless heat soak.
- **Hiding unused DLLs (`libxess`, `nvngx_dlssd`, `NRD`, `nvngx_dlssg`):** skips `XeSS init` cleanly on every boot and trims `~158 MB` page file overhead.
- **Things that hurt (don't use):** FSR Frame Gen (`613%` CPU, lower FPS), `-no_dma_engine`, `AsyncCompute=1`, `D3DM_MIN_LOD_CLAMP=1`, `D3DM_LOD_BIAS=1`, `DynamicResolutionTargetFPS=30` + `-allowDRSVsync`, `ProcessWorkingSetSize=3072`.
- **Charger note:** A **20W USB-C** adapter tops out around **`18.7 W`** actual delivery and drains the battery during heavy play (`AC-Drain`). A **35W USB-C** adapter delivered up to **`31.1 W`** with **`-0.04 W` avg battery flow** (`100% → 100%`).

## Metal HUD Shortcuts

- **Show / hide:** `Fn` + `Shift` + `F9`
- **Move corner:** `Fn` + `Shift` + `F7`

## Live Per-Rail CPU/GPU Power (Optional)

`log_power.py` tracks full-system watts without `sudo`. For live per-rail CPU/GPU wattage while playing:

```zsh
sudo powermetrics --samplers cpu_power,gpu_power -i 2000
```

## Notes on Other Backends Tested

- **Mullion `v0.5.1` (CrossOver x86_64):** Hit an `airconv` vertex→fragment mismatch (`AGXMetalG15G_C0 Code=3`) causing a black screen (`v0.6-alpha` is ARM64-Wine-only).
- **Mast `1.0.40` (ARM64 standalone):** Booted after installing VC++ 2015–2022 x64, but hit the same Mullion `0x80070057` black screen and defaulted to RT/High (`9.3 GB` VRAM + `4.7 GB` swap).
