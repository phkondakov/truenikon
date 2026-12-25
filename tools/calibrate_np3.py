#!/usr/bin/env python3
"""
Калибровка CAMERA_MATCH_MATRIX и BASELINE_EV для np3.rs
по паре экспортов одного и того же .NEF:
  --src : экспорт из TRUENIKON
  --ref : эталонный экспорт из Nikon NX Studio
"""
import argparse
import sys
import numpy as np
from pathlib import Path


def load_rgb_float(path: Path) -> np.ndarray:
    """Читает TIFF/PNG/JPEG в float32 [0.0..1.0], форма (H, W, 3)."""
    if path.suffix.lower() in {".tif", ".tiff"}:
        try:
            import tifffile
            arr = tifffile.imread(str(path))
        except Exception:
            from PIL import Image
            arr = np.array(Image.open(path))
    else:
        from PIL import Image
        arr = np.array(Image.open(path))

    if arr.ndim == 2:
        arr = np.stack([arr, arr, arr], axis=-1)
    if arr.shape[-1] > 3:
        arr = arr[..., :3]

    if arr.dtype == np.uint8:
        arr = arr.astype(np.float32) / 255.0
    elif arr.dtype == np.uint16:
        arr = arr.astype(np.float32) / 65535.0
    else:
        arr = np.clip(arr.astype(np.float32), 0.0, 1.0)
    return arr


def srgb_to_linear(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * (c ** (1.0 / 2.4)) - 0.055)


def luma(rgb: np.ndarray) -> np.ndarray:
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]


def main():
    parser = argparse.ArgumentParser(description="Калибровка np3.rs под Nikon NX Studio")
    parser.add_argument("--src", required=True, type=Path, help="Экспорт из TRUENIKON")
    parser.add_argument("--ref", required=True, type=Path, help="Эталон из Nikon NX Studio")
    parser.add_argument("--step", type=int, default=4, help="Шаг субдискретизации пикселей (по умолчанию 4)")
    parser.add_argument("--low", type=float, default=0.03, help="Нижний порог яркости sRGB")
    parser.add_argument("--high", type=float, default=0.92, help="Верхний порог яркости sRGB")
    args = parser.parse_args()

    src = load_rgb_float(args.src)
    ref = load_rgb_float(args.ref)

    if src.shape != ref.shape:
        print(f"ОШИБКА: размеры не совпадают: src={src.shape}, ref={ref.shape}", file=sys.stderr)
        print("Экспортируйте оба файла с одинаковым разрешением и без кропа.", file=sys.stderr)
        sys.exit(1)

    s = src[::args.step, ::args.step].reshape(-1, 3)
    r = ref[::args.step, ::args.step].reshape(-1, 3)

    s_max, s_min = s.max(axis=1), s.min(axis=1)
    r_max, r_min = r.max(axis=1), r.min(axis=1)
    mask = (s_min > args.low) & (s_max < args.high) & (r_min > args.low) & (r_max < args.high)

    s_lin = srgb_to_linear(s[mask])
    r_lin = srgb_to_linear(r[mask])

    if len(s_lin) < 1000:
        print(f"Предупреждение: мало валидных пикселей ({len(s_lin)}). Попробуйте --step 1 или расширьте --low/--high.")

    ls = np.maximum(luma(s_lin), 1e-5)
    lr = np.maximum(luma(r_lin), 1e-5)
    ratio = np.median(lr / ls)
    ev_offset = float(np.log2(ratio))

    s_norm = s_lin * ratio
    M_t, _, _, _ = np.linalg.lstsq(s_norm, r_lin, rcond=None)
    M = M_t.T

    err_before = np.abs(s[mask] - r[mask]).mean(axis=1) * 255.0
    pred_lin = np.clip(s_norm @ M.T, 0.0, 1.0)
    pred_srgb = linear_to_srgb(pred_lin)
    err_after = np.abs(pred_srgb - r[mask]).mean(axis=1) * 255.0

    print(f"\nВалидных пикселей: {len(s_lin):,}")
    print(f"Медианное отношение яркости: {ratio:.4f} (сдвиг: {ev_offset:+.3f} EV)")
    print(f"Средняя ошибка ΔRGB (0..255) ДО:    {err_before.mean():.2f} (p95: {np.percentile(err_before, 95):.2f})")
    print(f"Средняя ошибка ΔRGB (0..255) ПОСЛЕ: {err_after.mean():.2f} (p95: {np.percentile(err_after, 95):.2f})")

    print("\nСравнение яркости по зонам (sRGB src -> ref, дельта):")
    l_s_srgb = luma(s[mask])
    l_r_srgb = luma(r[mask])
    edges = np.linspace(0.05, 0.95, 10)
    for lo, hi in zip(edges[:-1], edges[1:]):
        bm = (l_s_srgb >= lo) & (l_s_srgb < hi)
        if bm.sum() > 50:
            ms, mr = l_s_srgb[bm].mean(), l_r_srgb[bm].mean()
            print(f"  [{lo:.2f}..{hi:.2f}]: src={ms:.3f}  ref={mr:.3f}  diff={mr - ms:+.3f}")

    print("\n--- Вставьте в crates/greycard-core/src/np3.rs ---")
    print("const CAMERA_MATCH_MATRIX: [[f32; 3]; 3] = [")
    for row in M:
        print(f"    [{row[0]:.5f}, {row[1]:.5f}, {row[2]:.5f}],")
    print("];")
    print(f"// Относительная поправка к текущему BASELINE_EV: {ev_offset:+.4f} EV")


if __name__ == "__main__":
    main()
