#!/usr/bin/env python3
"""
Clean rebranding script: OwpenGram Server -> FocusGram Server (@focusgram).

Usage:
  python3 scripts/rebrand_server.py <owpengram_server_src_dir>
"""
import os
import re
import sys
from pathlib import Path

PRODUCT_NAME = os.environ.get("OPRYGRAM_PRODUCT_NAME", "FocusGram")
PRODUCT_USERNAME = os.environ.get("OPRYGRAM_PRODUCT_USERNAME", "focusgram").lstrip("@")
ICON_PATH = os.environ.get("OPRYGRAM_ICON", "").strip()


def patch_file(path: Path, fn) -> bool:
    if not path.is_file():
        print(f"[SKIP] Missing: {path}")
        return False
    original = path.read_text(encoding="utf-8")
    updated = fn(original)
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print(f"[OK] Patched: {path}")
        return True
    print(f"[NOOP] Unchanged: {path}")
    return False


def replace_web_icons(root: Path, icon_file: Path) -> None:
    from PIL import Image

    if not icon_file.is_file():
        raise SystemExit(f"[ERR] Icon file not found: {icon_file}")

    base = Image.open(icon_file).convert("RGBA")
    w, h = base.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    square = base.crop((left, top, left + side, top + side))

    replaced = 0

    def save_png(path: Path, size: int) -> None:
        nonlocal replaced
        if path.exists():
            square.resize((size, size), Image.Resampling.LANCZOS).save(path, format="PNG")
            replaced += 1

    # Admin & public web logos embedded into Go binaries
    for rel, sz in (
        ("cmd/telesrv-admin/web/dist/logo.png", 192),
        ("cmd/telesrv-admin/web/public/logo.png", 192),
        ("internal/web/assets/logo.png", 192),
    ):
        save_png(root / rel, sz)

    # Web client (:2398) PNG icons & favicons
    img_dir = root / "internal" / "webclient" / "dist" / "assets" / "img"
    if img_dir.is_dir():
        png_sizes = {
            "android-chrome-36x36.png": 36,
            "android-chrome-48x48.png": 48,
            "android-chrome-72x72.png": 72,
            "android-chrome-96x96.png": 96,
            "android-chrome-144x144.png": 144,
            "android-chrome-192x192.png": 192,
            "android-chrome-256x256.png": 256,
            "android-chrome-384x384.png": 384,
            "android-chrome-512x512.png": 512,
            "apple-touch-icon.png": 180,
            "apple-touch-icon-precomposed.png": 180,
            "favicon-16x16.png": 16,
            "favicon-32x32.png": 32,
            "favicon-194x194.png": 194,
            "icon_square_192.png": 192,
            "icon_square_384.png": 384,
            "icon_square_512.png": 512,
            "logo_512.png": 512,
            "logo_filled_rounded.png": 512,
            "mstile-70x70.png": 70,
            "mstile-144x144.png": 144,
            "mstile-150x150.png": 150,
            "mstile-310x310.png": 310,
        }
        for fname, sz in png_sizes.items():
            save_png(img_dir / fname, sz)

        wide = img_dir / "mstile-310x150.png"
        if wide.exists():
            from PIL import Image as PILImage
            bg = PILImage.new("RGBA", (310, 150), (6, 14, 27, 255))
            fg = square.resize((140, 140), Image.Resampling.LANCZOS)
            bg.paste(fg, ((310 - 140) // 2, 5), fg)
            bg.save(wide, format="PNG")
            replaced += 1

        for ico_name in ("favicon.ico", "favicon_unread.ico"):
            ico_path = img_dir / ico_name
            if ico_path.exists():
                square.resize((64, 64), Image.Resampling.LANCZOS).save(
                    ico_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)]
                )
                replaced += 1

    print(f"[OK] Replaced {replaced} web/admin icon asset(s)")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: rebrand_server.py <source_dir>", file=sys.stderr)
        return 2

    root = Path(sys.argv[1]).resolve()
    if not (root / "cmd" / "telesrv").is_dir():
        print(f"[ERR] {root} does not look like owpengram-server", file=sys.stderr)
        return 1

    # 1. Rebrand default user-visible identity in internal/branding/branding.go
    def patch_branding(text: str) -> str:
        replacements = [
            ('ProductName:     "OwpenGram",', f'ProductName:     "{PRODUCT_NAME}",'),
            ('ProductUsername: "owpengram",', f'ProductUsername: "{PRODUCT_USERNAME}",'),
            ('DesktopAppName:  "OwpenGram Desktop",', f'DesktopAppName:  "{PRODUCT_NAME} Desktop",'),
            ('AndroidAppName:  "OwpenGram Android",', f'AndroidAppName:  "{PRODUCT_NAME} Android",'),
            ('IOSAppName:      "OwpenGram iOS",', f'IOSAppName:      "{PRODUCT_NAME} iOS",'),
            ('MacOSAppName:    "OwpenGram macOS",', f'MacOSAppName:    "{PRODUCT_NAME} macOS",'),
            ('WebAAppName:     "OwpenGram Web A",', f'WebAAppName:     "{PRODUCT_NAME} Web A",'),
            ('WebKAppName:     "OwpenGram Web K",', f'WebKAppName:     "{PRODUCT_NAME} Web K",'),
            ('PremiumName:     "OwpenGram Premium",', f'PremiumName:     "{PRODUCT_NAME} Premium",'),
            ('StarsName:       "OwpenGram Stars",', f'StarsName:       "{PRODUCT_NAME} Stars",'),
        ]
        for old, new in replacements:
            text = text.replace(old, new)
        return text

    patch_file(root / "internal" / "branding" / "branding.go", patch_branding)

    # 2. Rebrand Admin Panel HTML title (source + prebuilt dist)
    for rel in (
        "cmd/telesrv-admin/web/index.html",
        "cmd/telesrv-admin/web/dist/index.html",
    ):
        patch_file(
            root / rel,
            lambda t: t.replace("OwpenGram Admin", f"{PRODUCT_NAME} Owner & Admin").replace("OwpenGram", PRODUCT_NAME),
        )

    # 3. Update visible brand strings in prebuilt admin JS bundle (display text only)
    dist_assets = root / "cmd" / "telesrv-admin" / "web" / "dist" / "assets"
    if dist_assets.is_dir():
        for js in sorted(dist_assets.glob("*.js")):
            patch_file(
                js,
                lambda t: (
                    t.replace("OwpenGram Admin", f"{PRODUCT_NAME} Owner & Admin")
                    .replace("OwpenGram", PRODUCT_NAME)
                    .replace("@owpengram", f"@{PRODUCT_USERNAME}")
                ),
            )

    # 4. Rebrand Web Client (:2398) HTML & manifests
    for rel in (
        "internal/webclient/dist/index.html",
        "internal/webclient/dist/embed.html",
        "internal/webclient/dist/site.webmanifest",
        "internal/webclient/dist/site_apple.webmanifest",
    ):
        patch_file(
            root / rel,
            lambda t: (
                t.replace("OwpenGram Web", f"{PRODUCT_NAME} Web")
                .replace("OwpenGram", PRODUCT_NAME)
                .replace("@owpengram", f"@{PRODUCT_USERNAME}")
            ),
        )

    # 5. Replace embedded logos & webclient favicons
    if ICON_PATH:
        replace_web_icons(root, Path(ICON_PATH).resolve())

    print(f"[DONE] Rebranded server identity to {PRODUCT_NAME} (@{PRODUCT_USERNAME})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
