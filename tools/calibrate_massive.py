#!/usr/bin/env python3
"""
Массовый анализ экспортов TRUENIKON vs Nikon NX Studio на сотнях кадров.
Выводит:
  - общую статистику ΔRGB (mean, median, p95)
  - топ-10 худших кадров
  - разбивку ошибок по каналам R/G/B, зонам яркости и оттенкам (кожа/красный, зелёный, синий и т.д.)
  - остаточные BASE_MATCH_CURVE и CAMERA_MATCH_MATRIX для np3.rs
"""
import argparse
import re
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from calibrate_np3 import load_rgb_float, srgb_to_linear, linear_to_srgb, luma

EXTS = {".tif", ".tiff", ".png", ".jpg", ".jpeg"}


def norm_key(path: Path) -> str:
    return re.sub(r"[-_]\d{1,2}$", "", path.stem.lower())


def collect_images(folder: Path) -> dict[str, Path]:
    out = {}
    for p in sorted(folder.iterdir()):
        if p.is_file() and p.suffix.lower() in EXTS:
            out[norm_key(p)] = p
    return out


def rgb_to_hue_sat(rgb: np.ndarray):
    cmax = rgb.max(axis=1)
    cmin = rgb.min(axis=1)
    delta = cmax - cmin
    sat = np.where(cmax > 1e-5, delta / np.maximum(cmax, 1e-5), 0.0)

    hue = np.zeros_like(cmax)
    nz = delta > 1e-5
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]

    mr = nz & (cmax == r)
    mg = nz & (cmax == g)
    mb = nz & (cmax == b)

    hue[mr] = ((g[mr] - b[mr]) / delta[mr]) % 6.0
    hue[mg] = ((b[mg] - r[mg]) / delta[mg]) + 2.0
    hue[mb] = ((r[mb] - g[mb]) / delta[mb]) + 4.0
    hue = hue * 60.0  # [0..360)
    return hue, sat


def main():
    parser = argparse.ArgumentParser(description="Массовая калибровка np3.rs")
    parser.add_argument("--src-dir", required=True, type=Path, help="Папка TRUENIKON")
    parser.add_argument("--ref-dir", required=True, type=Path, help="Папка Nikon NX Studio")
    parser.add_argument("--per-image", type=int, default=8000, help="Пикселей с каждого кадра")
    parser.add_argument("--step", type=int, default=8, help="Предварительный шаг субдискретизации")
    args = parser.parse_args()

    srcs = collect_images(args.src_dir)
    refs = collect_images(args.ref_dir)
    keys = sorted(set(srcs) & set(refs))

    if not keys:
        print("ОШИБКА: не найдено ни одной совпадающей пары.", file=sys.stderr)
        sys.exit(1)

    print(f"Найдено пар: {len(keys)} (в src: {len(srcs)}, в ref: {len(refs)})")
    print("Читаю и сравниваю кадры...")

    all_s, all_r = [], []
    per_file = []
    skipped = 0
    rotated = 0

    for i, k in enumerate(keys, 1):
        sp, rp = srcs[k], refs[k]
        try:
            s_img = load_rgb_float(sp)
            r_img = load_rgb_float(rp)
        except Exception as e:
            print(f"  [!] Ошибка чтения {sp.name}: {e}")
            skipped += 1
            continue

        if s_img.shape != r_img.shape:
            if s_img.shape[:2] == r_img.shape[:2][::-1]:
                c1 = np.rot90(s_img, 1)
                c3 = np.rot90(s_img, 3)
                e1 = np.abs(c1[::16, ::16] - r_img[::16, ::16]).mean()
                e3 = np.abs(c3[::16, ::16] - r_img[::16, ::16]).mean()
                s_img = c1 if e1 <= e3 else c3
                rotated += 1
            else:
                skipped += 1
                continue

        s = s_img[::args.step, ::args.step].reshape(-1, 3)
        r = r_img[::args.step, ::args.step].reshape(-1, 3)
        mask = (s.min(1) > 0.02) & (s.max(1) < 0.96) & (r.min(1) > 0.02) & (r.max(1) < 0.96)
        s, r = s[mask], r[mask]

        if len(s) < 500:
            skipped += 1
            continue

        if len(s) > args.per_image:
            idx = np.linspace(0, len(s) - 1, args.per_image, dtype=int)
            s, r = s[idx], r[idx]

        err = np.abs(s - r).mean(axis=1) * 255.0
        per_file.append((float(err.mean()), float(np.percentile(err, 95)), sp.name))
        all_s.append(s)
        all_r.append(r)

        if i % 25 == 0 or i == len(keys):
            print(f"  Обработано {i}/{len(keys)}...")

    if not all_s:
        print("ОШИБКА: ни одна пара не прошла проверку.", file=sys.stderr)
        sys.exit(1)

    S = np.concatenate(all_s, axis=0)
    R = np.concatenate(all_r, axis=0)
    diff = (R - S) * 255.0
    abs_err = np.abs(diff).mean(axis=1)

    print(f"\n=== СВОДКА ({len(per_file)} пар, пропущено: {skipped}, автоповорот: {rotated}) ===")
    print(f"Всего пикселей в расчёте: {len(S):,}")
    print(f"ΔRGB (0..255): mean={abs_err.mean():.2f}  median={np.median(abs_err):.2f}  p95={np.percentile(abs_err, 95):.2f}")

    # По каналам
    print("\n--- Ошибка по каналам (ref - src, шкала 0..255) ---")
    for idx, name in enumerate(["R", "G", "B"]):
        print(f"  {name}: сдвиг={diff[:, idx].mean():+6.2f}   MAE={np.abs(diff[:, idx]).mean():5.2f}")

    # По зонам яркости (sRGB)
    ls, lr = luma(S), luma(R)
    print("\n--- Сдвиг яркости по зонам (ref - src, sRGB 0..1) ---")
    for lo, hi, label in [
        (0.02, 0.25, "Тени      "),
        (0.25, 0.55, "Средние   "),
        (0.55, 0.80, "Светлые   "),
        (0.80, 0.96, "Хайлайты  "),
    ]:
        bm = (ls >= lo) & (ls < hi)
        if bm.sum() > 100:
            print(f"  {label} [{lo:.2f}..{hi:.2f}]: diff={(lr[bm] - ls[bm]).mean():+.4f}   ΔRGB={abs_err[bm].mean():.2f}")

    # По оттенкам (где сидит основной цвет)
    hue, sat = rgb_to_hue_sat(R)
    print("\n--- Ошибка по оттенкам (где sat > 0.15) ---")
    neutral = sat <= 0.15
    if neutral.sum() > 100:
        d = diff[neutral]
        print(f"  Нейтральные ({neutral.mean()*100:4.1f}%): ΔRGB={abs_err[neutral].mean():5.2f}  R={d[:,0].mean():+5.1f} G={d[:,1].mean():+5.1f} B={d[:,2].mean():+5.1f}")
    bands = [
        ("Красный/кожа", (hue >= 345) | (hue < 20)),
        ("Оранж/жёлтый", (hue >= 20) & (hue < 70)),
        ("Зелёный     ", (hue >= 70) & (hue < 165)),
        ("Голуб/синий ", (hue >= 165) & (hue < 260)),
        ("Пурпур/мадж.", (hue >= 260) & (hue < 345)),
    ]
    for label, bmask in bands:
        m = bmask & (sat > 0.15)
        if m.sum() > 100:
            d = diff[m]
            print(f"  {label} ({m.mean()*100:4.1f}%): ΔRGB={abs_err[m].mean():5.2f}  R={d[:,0].mean():+5.1f} G={d[:,1].mean():+5.1f} B={d[:,2].mean():+5.1f}")

    # Топ-10 худших кадров
    per_file.sort(reverse=True)
    print("\n--- Топ-10 худших кадров ---")
    for mean_e, p95_e, name in per_file[:10]:
        print(f"  {name:<24} ΔRGB={mean_e:5.2f}  p95={p95_e:5.2f}")

    # Остаточные кривая и матрица
    qs = np.linspace(0.0, 1.0, 17)
    xs = np.quantile(ls, qs)
    ys = np.quantile(lr, qs)
    ls_mapped = np.interp(ls, xs, ys)
    gain = ls_mapped / np.maximum(ls, 1e-4)
    S_toned = np.clip(S * gain[:, None], 0.0, 1.0)

    S_lin = srgb_to_linear(S_toned)
    R_lin = srgb_to_linear(R)
    M_t, _, _, _ = np.linalg.lstsq(S_lin, R_lin, rcond=None)
    M = M_t.T

    pred = linear_to_srgb(np.clip(S_lin @ M.T, 0.0, 1.0))
    err1 = np.abs(S_toned - R).mean(axis=1) * 255.0
    err2 = np.abs(pred - R).mean(axis=1) * 255.0

    print("\n=== Потенциал улучшения (поверх текущих экспортов) ===")
    print(f"ΔRGB текущий:                 {abs_err.mean():.2f} (p95: {np.percentile(abs_err, 95):.2f})")
    print(f"ΔRGB после общей кривой:      {err1.mean():.2f} (p95: {np.percentile(err1, 95):.2f})")
    print(f"ΔRGB после кривой + матрицы:  {err2.mean():.2f} (p95: {np.percentile(err2, 95):.2f})")

    print("\n--- Остаточная BASE_MATCH_CURVE (src -> ref) ---")
    for x, y in zip(xs[::2], ys[::2]):
        print(f"    ({x:.3f}, {y:.3f}),")

    print("\n--- Остаточная CAMERA_MATCH_MATRIX (M_res) ---")
    for row in M:
        print(f"    [{row[0]:.5f}, {row[1]:.5f}, {row[2]:.5f}],")


if __name__ == "__main__":
    main()
