# TRUENIKON

An open-source macOS RAW photo editor (**Apple Silicon**, Nikon-focused workflow), forked from [greycard](https://github.com/jessolmstead/greycard) by [Jess Olmstead](https://github.com/jessolmstead). Free software under **GNU GPL v3**.

Original licenses and third-party notices are kept in `LICENSE` and `packaging/notices/`.

## Why TRUENIKON

**TRUENIKON** (`net.kondakov.truenikon`) is a personal fork and packaging track built on top of `greycard` for fast Nikon RAW editing on Apple Silicon (tested on M4):

- **No NX Studio round-trips for editing:** `.NP3` profiles are auto-converted on import inside the app, so you do not need to open them in Nikon NX Studio just to edit.
- **Unified RAW & JPEG profiles:** use the same profile across RAW and JPEG workflows in one place.
- **Apple Silicon runtime & packaging:** bundled `libonnxruntime.dylib` and `libwebgpu_dawn.dylib` (`@loader_path`), CoreML (fp16) learned denoise (`denoise-v19.onnx` cached on first use), ad-hoc signed `TRUENIKON.app`, and UDZO `.dmg` (`TRUENIKON-1.0.0.dmg`).

## Download & Install

- **macOS (Apple Silicon):** Download `TRUENIKON-1.0.0.dmg` from the [releases page](https://github.com/phkondakov/truenikon/releases/latest), open it, and drag **TRUENIKON** to `Applications`. Because the DMG is ad-hoc signed, on first launch you may need to allow it in *System Settings → Privacy & Security* or remove the quarantine attribute.
- **Linux (experimental / contributors):** Building from source via Cargo works (Rust core + Slint UI), without CoreML:
  - System dependencies (see `docs/building.md` for distro packages): `lcms2`, `fontconfig`, `wayland`, `xkbcommon`.
  - Build: `cargo build --release -p greycard-ui -p greycard-cli`.
  - Packaging scripts (`scripts/package.sh`, `scripts/appimage.sh`, `packaging/linux/AppRun`, `packaging/linux/greycard.xml`) still expect upstream `greycard` binary/asset names and need Linux host testing and PRs.

## Upstream Features & Cameras

Core RAW processing, masks, scopes, AI denoising, library indexing, and camera support come from [greycard](https://github.com/jessolmstead/greycard):

- **Cameras:** Opens what `rawler` decodes; tested on Canon, Fujifilm GFX and X-Trans, Nikon, Sony, Panasonic, Olympus/OM System, Pentax, Leica, Ricoh, Samsung, Hasselblad, and GoPro RAWs.
- **Nikon High Efficiency (HE):** Only available in a source build with the `nikon-he` feature enabled.
- **Docs & notes:** [User guide](docs/user-guide.md) · [Building from source](docs/building.md) · [Contributing](CONTRIBUTING.md) · [Changelog](docs/changelog.md).

## Contributing & Feedback

- Test `.NP3` conversions and Nikon RAW/JPEG files, and open an issue with camera model, logs, and repro steps.
- Pull requests are welcome for Apple Silicon/macOS polish, Linux packaging/AppImage support, Slint UI, and docs.

## License

GNU GPL v3 (`GPL-3.0-or-later`). This repository includes components derived from `greycard` and third-party open-source projects; see `LICENSE` and `packaging/notices/`.
