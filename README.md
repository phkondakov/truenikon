<div align="center">

# **TRUENIKON v1.0.2**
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
- **Capture One–calibrated HDR Highlights & Shadows (new in v1.0.2):** replaced arbitrary tone heuristics with smooth sigmoidal EV-shift curves measured from real **Capture One** TIFF exports (Linear Response, Nikon Zf):
  - **Shadows:** smooth lift up to ~`+2.6 EV` in deep shadows (center `-1.0 EV`, width `1.05`) with a natural roll-off into midtones, behaving nearly symmetrically in reverse (`-2.4 EV`).
  - **Highlights:** smooth recovery up to ~`-1.05 EV` into the brightest highlights (center `+1.65 EV`, width `0.45`) with no roll-back or clipping artifacts at the white point.
- **Extended Speed Edit range (new in v1.0.2):** `Midtones`, `Highlights`, and `Shadows` sliders are expanded to **`-2.0 .. +2.0`**, matching the full `-100 .. +100` travel in Capture One.
- **Nikon & Apple Silicon focus:** tuned for Apple Silicon (M4) with bundled ONNX/WebGPU runtime (`libonnxruntime.dylib`, `libwebgpu_dawn.dylib` via `@loader_path`) and CoreML (fp16) denoise (`denoise-v19.onnx` cached on first use).
- **No NX Studio required for editing:** `.NP3` profiles are auto-converted on import inside the app, so you no longer need to round-trip through Nikon NX Studio just to edit.
- **Portable `.NP3` preset export:** export your own `.NP3` Picture Control files that work out of the box in Nikon NX Studio on any machine — no local Desktop template dependencies required.
- **Unified RAW & JPEG profiles:** use the same profile across RAW and JPEG workflows in one place.
- **Capture One–style editing shortcuts:** added keyboard shortcuts modeled after Capture One for faster editing workflow.
- **Packaging:** rebranded bundle (`net.kondakov.truenikon`), ad-hoc signing, and UDZO `.dmg` (`TRUENIKON-v1.0.2.dmg`).

### How to import & use `.NP3` files
1. **Via the app UI:** open the profiles/presets panel (Looks / Picture Controls) and click **Import** (or drag and drop a `.NP3` file into the editor window).
2. **Manually (folder):** copy your `.NP3` files into `~/Library/Application Support/greycard/looks/Nikon_NP3/` and restart `TRUENIKON`.
3. **Apply & export:** select the profile for your RAW/JPEG file, fine-tune `Shadows` / `Highlights`, and export to JPEG. To save your own tweaks for Nikon NX Studio or your camera, use **Export `.NP3`**.

*(To load a `.NP3` file onto a Nikon camera, copy it to your memory card under `NIKON/CUSTOMPC/`, then import it on-camera via **Photo Shooting Menu → Manage Picture Control → Load/save → Copy to camera**.)*

### Comparison: Nikon NX Studio vs upstream greycard vs TRUENIKON

| Feature | Nikon NX Studio | Upstream greycard | TRUENIKON v1.0.2 |
| :--- | :--- | :--- | :--- |
| **macOS Speed** | Sluggish on large batches and slider adjustments | Very fast (Rust) | Very fast (Rust, tuned for Apple Silicon M4) |
| **`.NP3` Support** | Native, but slow | Basic / no portable export focus | Auto-convert on import + **portable `.NP3` export** without local dependencies |
| **Shadows / Highlights Math** | Nikon's proprietary engine | Heuristic curves (dip in peak highlights, narrower shadow toe) | **Measured EV sigmoids** calibrated directly against Capture One |
| **Speed Edit Range** | Standard | Narrower slider bounds | Extended to **`-2.0 .. +2.0`** (full ±100 C1 equivalent) |
| **Shortcuts** | Nikon layout | Default layout | Capture One–style keyboard shortcuts |
| **Best For** | Official all-in-one cataloging & occasional editing | Open-source experimental RAW editing | Fast real-world Nikon workflow: apply `.NP3`, shape tones like C1, export JPEG |

### Platform support & building from source
- **macOS (Apple Silicon):** primary target and ready-to-use `TRUENIKON-v1.0.2.dmg`. On first launch, you may need to allow the ad-hoc signed app in *System Settings → Privacy & Security* or remove the quarantine attribute.
- **Linux:** building from source via `cargo` is possible in principle (Rust core + Slint UI), but without CoreML, without the macOS `.dylib`/`.dmg` packaging script, and without CI workflows in this snapshot (check `Cargo.toml` and `docs/` for dependencies).

### How to contribute
Test `.NP3` profiles and Nikon RAW/JPEG files, report issues with logs/repro steps, or send PRs for macOS builds, Linux packaging, Slint UI, and docs.

---

### Описание на русском
Открытый RAW-фоторедактор для macOS (**Apple Silicon**, фокус на Nikon) на базе [greycard](https://github.com/jessolmstead/greycard) от `jessolmstead`. Распространяется бесплатно под **GNU GPL v3**. Исходный код находится в этом репозитории; оригинальные лицензии и уведомления сохранены в `LICENSE` и `packaging/notices/`.

### Основные возможности и отличия от greycard
- **Откалиброванные кривые HDR Highlights и Shadows (новое в v1.0.2):** ползунки теней и светов переведены с эвристик на точные гладкие сигмоиды в стопах (EV), снятые с реальных TIFF-выводов **Capture One** (Linear Response, Nikon Zf):
  - **Shadows:** мягкий подъём до ~`+2.6 EV` в глубоких тенях (центр `-1.0 EV`, ширина `1.05`) с естественным переходом в средние тона — почти симметрично работает и в минус (`-2.4 EV`).
  - **Highlights:** плавное восстановление до ~`-1.05 EV` на самых светах (центр `+1.65 EV`, ширина `0.45`) без провала и «грязи» в области белого.
- **Расширенный диапазон Speed Edit (новое в v1.0.2):** ползунки `Midtones`, `Highlights` и `Shadows` расширены до **`-2.0 .. +2.0`**, что даёт полный запас хода, сопоставимый с `-100 .. +100` в Capture One.
- **Фокус на Nikon и Apple Silicon:** сборка под M4 с упакованным рантаймом ONNX/WebGPU (`libonnxruntime.dylib`, `libwebgpu_dawn.dylib` с `@loader_path`) и CoreML (fp16) шумодавом (`denoise-v19.onnx` кэшируется при первом запуске).
- **Без NX Studio для редактирования:** профили `.NP3` автоматически конвертируются при добавлении в приложение — не нужно открывать их в NX Studio ради правок.
- **Портативный экспорт пресетов `.NP3`:** сохраняйте собственные настройки в `.NP3`-файлы, которые открываются в Nikon NX Studio на любом компьютере — без привязки к локальным шаблонам на рабочем столе.
- **Единый профиль для RAW и JPEG:** один и тот же профиль можно применять и в RAW-, и в JPEG-сценарии.
- **Горячие клавиши как в Capture One:** добавлены клавиатурные сокращения для редактирования в стиле Capture One.
- **Упаковка:** ребрендинг бандла (`net.kondakov.truenikon`), ad-hoc подпись и образ `TRUENIKON-v1.0.2.dmg` (при первом запуске на macOS может потребоваться разрешить открытие в *Системные настройки → Конфиденциальность и безопасность* или снять атрибут карантина).

### Как импортировать и использовать `.NP3`
1. **Через интерфейс приложения:** откройте раздел профилей / пресетов (Looks / Picture Controls) и нажмите **Import** (либо перетащите готовый `.NP3`-файл прямо в окно редактора).
2. **Вручную (папкой):** скопируйте ваши `.NP3`-файлы в системную директорию профилей `~/Library/Application Support/greycard/looks/Nikon_NP3/` и перезапустите `TRUENIKON`.
3. **Применение и экспорт:** выберите нужный `.NP3` для открытого RAW/JPEG-файла, при необходимости дотяните `Shadows` / `Highlights` и экспортируйте в JPEG. Чтобы сохранить свои настройки для камеры или NX Studio — используйте **Export `.NP3`**.

*(Для загрузки `.NP3` в камеру Nikon скопируйте файл на карту памяти в папку `NIKON/CUSTOMPC/` и импортируйте через меню камеры: **Photo Shooting Menu → Manage Picture Control → Load/save → Copy to camera**.)*

### Сравнение: Nikon NX Studio, оригинальный greycard и TRUENIKON

| Критерий | Nikon NX Studio | Оригинальный greycard | TRUENIKON v1.0.2 |
| :--- | :--- | :--- | :--- |
| **Скорость на macOS** | Заметно тормозит на больших сериях и при работе с ползунками | Очень быстрый (Rust) | Очень быстрый (Rust, оптимизация под Apple Silicon M4) |
| **Работа с `.NP3`** | Родная поддержка, но медленно | Базовая / без фокуса на переносимости | Автоконвертация при импорте + **портативный экспорт `.NP3`** без локальных зависимостей |
| **Кривые Shadows / Highlights** | Собственная обработка Nikon | Базовые эвристики (провал в самых светах, резкий край в тенях) | **Точные сигмоиды в EV**, откалиброванные по Capture One |
| **Диапазон Speed Edit** | Стандартный | Ограниченный ход ползунков | Расширен до **`-2.0 .. +2.0`** (полный эквивалент ±100 в C1) |
| **Горячие клавиши** | Раскладка Nikon | По умолчанию | В стиле Capture One |
| **Сценарий использования** | Официальный комбайн для каталогизации и редкой правки | Экспериментальный open-source RAW-редактор | Быстрый рабочий инструмент фотографа: накинуть `.NP3`, дотянуть свет/тени как в C1, вывести JPEG |

### Платформы и сборка из исходников
- **macOS (Apple Silicon):** основной поддерживаемый вариант и готовый `TRUENIKON-v1.0.2.dmg`.
- **Linux:** собрать из исходников через `cargo` можно (ядро на Rust и UI на Slint), но без CoreML, без macOS-скрипта упаковки и без готовых CI-воркфлоу в этом слепке — детали зависимостей и бэкендов нужно смотреть в `Cargo.toml` и `docs/`.

### Как помочь проекту
Тестируйте `.NP3`-профили и RAW/JPEG-файлы Nikon, заводите issues с логами и шагами воспроизведения или присылайте PR для сборок под macOS, упаковки под Linux, UI на Slint и документации.
