#!/usr/bin/env python3
"""
Clean rebranding script: OwpenGram Server -> OpryGram Server.

Usage:
  python3 scripts/rebrand_server.py <owpengram_server_src_dir>
"""
import os
import re
import sys
from pathlib import Path

PRODUCT_NAME = os.environ.get("OPRYGRAM_PRODUCT_NAME", "OpryGram")
PRODUCT_USERNAME = os.environ.get("OPRYGRAM_PRODUCT_USERNAME", "oprygram")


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
            lambda t: t.replace("OwpenGram Admin", f"{PRODUCT_NAME} Owner & Admin"),
        )

    # 3. Lightly update visible brand string in prebuilt admin JS bundle (display text only)
    dist_assets = root / "cmd" / "telesrv-admin" / "web" / "dist" / "assets"
    if dist_assets.is_dir():
        for js in sorted(dist_assets.glob("*.js")):
            patch_file(
                js,
                lambda t: re.sub(r"OwpenGram Admin", f"{PRODUCT_NAME} Admin", t),
            )

    print(f"[DONE] Rebranded server identity to {PRODUCT_NAME} (@{PRODUCT_USERNAME})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
