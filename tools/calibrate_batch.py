#!/usr/bin/env python3
"""
Пакетное сравнение экспортов TRUENIKON и Nikon NX Studio по двум папкам.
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
    stem = path.stem.lower()
    # Срезаем только короткий суффикс экспорта (-1, _01, -2), но не 4-значный номер кадра
    return re.sub(r"[-_]\d{1,2}$", "", stem)


def collect_images(folder: Path) -> dict[str, Path]:
    out = {}
    for p in sorted(folder.iterdir()):
        if p.is_file() and p.suffix.lower() in EXTS:
            out[norm_key(p)] = p
    return out


def main():
    parser = argparse.ArgumentParser(description="Пакетная калибровка np3.rs по нескольким парам")
    parser.add_argument("--src-dir", required=True, type=Path, help="Папка с экспортами TRUENIKON")
    parser.add_argument("--ref-dir", required=True, type=Path, help="Папка с эталонами Nikon NX Studio")
    parser.add_argument("--step", type=int, default=6, help="Шаг субдискретизации (по умолчанию 6)")
    args = parser.parse_args()

    srcs = collect_images(args.src_dir)
    refs = collect_images(args.ref_dir)
    keys = sorted(set(srcs) & set(refs))

    if not keys:
        print("ОШИБКА: не найдено ни одной совпадающей пары файлов.", file=sys.stderr)
        print(f"  src-dir: {list(srcs.keys())}", file=sys.stderr)
        print(f"  ref-dir: {list(refs.keys())}", file=sys.stderr)
        sys.exit(1)

    print(f"Найдено пар: {len(keys)}")
    only_src = sorted(set(srcs) - set(refs))
    only_ref = sorted(set(refs) - set(srcs))
    if only_src:
        print(f"  Только в trunikon ({len(only_src)}): {[srcs[k].name for k in only_src]}")
    if only_ref:
        print(f"  Только в nx ({len(only_ref)}): {[refs[k].name for k in only_ref]}")
    print()

    all_s = []
    all_r = []

    print(f"{'Файл':<20} {'ΔRGB текущ.':>12} {'ΔRGB p95':>10} {'Размер':>14}")
    print("-" * 60)

    for k in keys:
        sp, rp = srcs[k], refs[k]
        s_img = load_rgb_float(sp)
        r_img = load_rgb_float(rp)
        if s_img.shape != r_img.shape:
            if s_img.shape[:2] == r_img.shape[:2][::-1]:
                # Пробуем оба поворота на 90° и берём тот, где ниже ошибка
                c1 = np.rot90(s_img, 1)
                c3 = np.rot90(s_img, 3)
                e1 = np.abs(c1[::16, ::16] - r_img[::16, ::16]).mean()
                e3 = np.abs(c3[::16, ::16] - r_img[::16, ::16]).mean()
                s_img = c1 if e1 <= e3 else c3
                angle = 90 if e1 <= e3 else 270
                print(f"{sp.name:<20} [автоповорот {angle}°]")
            else:
                print(f"{sp.name:<20} ПРОПУСК (размеры {s_img.shape} != {r_img.shape})")
                continue

        s = s_img[::args.step, ::args.step].reshape(-1, 3)
        r = r_img[::args.step, ::args.step].reshape(-1, 3)
        mask = (s.min(1) > 0.02) & (s.max(1) < 0.96) & (r.min(1) > 0.02) & (r.max(1) < 0.96)
        s, r = s[mask], r[mask]

        max_pts = 80_000
        if len(s) > max_pts:
            idx = np.linspace(0, len(s) - 1, max_pts, dtype=int)
            s, r = s[idx], r[idx]

        err = np.abs(s - r).mean(axis=1) * 255.0
        print(f"{sp.name:<20} {err.mean():>12.2f} {np.percentile(err, 95):>10.2f} {str(s_img.shape[:2]):>14}")

        all_s.append(s)
        all_r.append(r)

    if not all_s:
        sys.exit(1)

    S = np.concatenate(all_s, axis=0)
    R = np.concatenate(all_r, axis=0)

    ls, lr = luma(S), luma(R)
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

    err0 = np.abs(S - R).mean(axis=1) * 255.0
    err1 = np.abs(S_toned - R).mean(axis=1) * 255.0
    err2 = np.abs(pred - R).mean(axis=1) * 255.0

    print("\n=== Итого по всем кадрам ===")
    print(f"ΔRGB (0..255) текущий:                {err0.mean():.2f} (p95: {np.percentile(err0, 95):.2f})")
    print(f"ΔRGB после общей кривой:              {err1.mean():.2f} (p95: {np.percentile(err1, 95):.2f})")
    print(f"ΔRGB после общей кривой + матрицы:    {err2.mean():.2f} (p95: {np.percentile(err2, 95):.2f})")

    print("\n--- Для crates/greycard-core/src/np3.rs ---")
    print("const BASE_MATCH_CURVE: [(f32, f32); 11] = [")
    print("    (0.000, 0.000),")
    for x, y in zip(xs[::2], ys[::2]):
        print(f"    ({x:.3f}, {y:.3f}),")
    print("    (1.000, 1.000),")
    print("];\n")
    print("const CAMERA_MATCH_MATRIX: [[f32; 3]; 3] = [")
    for row in M:
        print(f"    [{row[0]:.5f}, {row[1]:.5f}, {row[2]:.5f}],")
    print("];")


if __name__ == "__main__":
    main()
