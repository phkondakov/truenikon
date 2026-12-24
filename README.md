<div align="center">

# **TRUENIKON 1.0.0**
<img width="220" height="220" alt="truenikon_icon" src="https://github.com/user-attachments/assets/62051595-02ce-4abd-88f0-44b91c0519eb" />

<details>
<summary>Interface screenshots (click to expand / click image for full size)</summary>
<br>
<p align="center">
  <a href="https://github.com/user-attachments/assets/e895d899-5f4b-4011-ada4-031ade2196bb">
    <img width="220" alt="TRUENIKON UI screenshot 1" src="https://github.com/user-attachments/assets/e895d899-5f4b-4011-ada4-031ade2196bb" />
  </a>
  <a href="https://github.com/user-attachments/assets/8734f05d-f638-4567-adfd-cec377da2405">
    <img width="460" alt="TRUENIKON UI screenshot 2" src="https://github.com/user-attachments/assets/8734f05d-f638-4567-adfd-cec377da2405" />
  </a>
</p>
</details>

</div>

Open-source RAW photo editor for macOS (**Apple Silicon**, Nikon-focused workflow), built on [greycard](https://github.com/jessolmstead/greycard) by `jessolmstead`.
Released under **GNU GPL v3**. Source code is in this repository; original licenses and notices remain in `LICENSE` and `packaging/notices/`.

### Key features & changes on top of greycard
- **Nikon & Apple Silicon focus:** tuned for Apple Silicon (M4) with bundled ONNX/WebGPU runtime (`libonnxruntime.dylib`, `libwebgpu_dawn.dylib` via `@loader_path`) and CoreML (fp16) denoise (`denoise-v19.onnx` cached on first use)
- **No NX Studio required for editing:** `.NP3` profiles are auto-converted on import inside the app, so you no longer need to round-trip through Nikon NX Studio just to edit
- **Unified RAW & JPEG profiles:** use the same profile across RAW and JPEG workflows in one place
- **Capture One–style editing shortcuts:** added keyboard shortcuts modeled after Capture One for faster editing workflow
- **Packaging:** rebranded bundle (`net.kondakov.truenikon`), ad-hoc signing, and UDZO `.dmg` (`TRUENIKON-1.0.0.dmg`)

### Platform support & building from source
- **macOS (Apple Silicon):** primary target and ready-to-use `TRUENIKON-1.0.0.dmg`. On first launch, you may need to allow the ad-hoc signed app in *System Settings → Privacy & Security* or remove the quarantine attribute.
- **Linux:** building from source via `cargo` is possible in principle (Rust core + Slint UI), but without CoreML, without the macOS `.dylib`/`.dmg` packaging script, and without CI workflows in this snapshot (check `Cargo.toml` and `docs/` for dependencies).

### How to contribute
Test `.NP3` profiles and Nikon RAW/JPEG files, report issues with logs/repro steps, or send PRs for macOS builds, Linux packaging, Slint UI, and docs.

---

### Описание на русском
Открытый RAW-фоторедактор для macOS (**Apple Silicon**, фокус на Nikon) на базе [greycard](https://github.com/jessolmstead/greycard) от `jessolmstead`. Распространяется бесплатно под **GNU GPL v3**.

- **Фокус на Nikon и Apple Silicon:** сборка под M4 с упакованным рантаймом ONNX/WebGPU (`libonnxruntime.dylib`, `libwebgpu_dawn.dylib` с `@loader_path`) и CoreML (fp16) шумодавом (`denoise-v19.onnx` кэшируется при первом запуске)
- **Без NX Studio для редактирования:** профили `.NP3` автоматически конвертируются при добавлении в приложение — не нужно открывать их в NX Studio ради правок
- **Единый профиль для RAW и JPEG:** один и тот же профиль можно применять и в RAW-, и в JPEG-сценарии
- **Горячие клавиши как в Capture One:** добавлены клавиатурные сокращения для редактирования в стиле Capture One
- **Упаковка:** ребрендинг бандла (`net.kondakov.truenikon`), ad-hoc подпись и образ `TRUENIKON-1.0.0.dmg` (при первом запуске на macOS может потребоваться разрешить открытие в настройках безопасности)

### Платформы и сборка из исходников
- **macOS (Apple Silicon):** основной поддерживаемый вариант и готовый `.dmg`.
- **Linux:** собрать из исходников через `cargo` можно (ядро на Rust и UI на Slint), но без CoreML, без macOS-скрипта упаковки и без готовых CI-воркфлоу в этом слепке — детали зависимостей и бэкендов нужно смотреть в `Cargo.toml` и `docs/`.
