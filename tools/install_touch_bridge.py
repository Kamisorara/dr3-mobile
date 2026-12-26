#!/usr/bin/env python3
"""Install the Phase 1 skill-binding bridge into the pinned nxnative checkout.
third_party/nxnative is ignored and reconstructed by dr3.py bootstrap, so the
touch bridge cannot live directly in that tree. This installer is idempotent and
fails loudly if the pinned source no longer has the expected D3 anchor text.
"""
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "third_party/nxnative/dm"
PAYLOAD = ROOT / "patches/touch_bridge"
IOS_SOURCES = UPSTREAM / "ios/Sources"

COPIES = [
    "dm_touch_game_bridge.c",
    "dm_touch_game_identity.c",
    "dm_touch_game_identity.h",
    "dm_touch_game_state.c",
    "dm_touch_game_state.h",
    "dm_touch_native_art.h",
]

HOST_COPIES = [
    "hle_binding_obs.c",
]


def replace(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8", newline="")
    if new in text:
        return
    if text.count(old) != 1:
        raise SystemExit(f"[x] touch bridge anchor not unique in {path}: {old!r}")
    path.write_text(text.replace(old, new), encoding="utf-8", newline="")


def main() -> int:
    if not UPSTREAM.exists():
        raise SystemExit("[x] third_party/nxnative missing; run tools/dr3.py bootstrap")
    if not (UPSTREAM / "host/lan_native.h").exists():
        raise SystemExit("[x] base nxnative patch is not applied yet")

    IOS_SOURCES.mkdir(parents=True, exist_ok=True)
    for name in COPIES:
        source = PAYLOAD / name
        if not source.is_file():
            raise SystemExit(f"[x] missing touch bridge payload: {source}")
        shutil.copyfile(source, IOS_SOURCES / name)
    for name in HOST_COPIES:
        source = PAYLOAD / name
        if not source.is_file():
            raise SystemExit(f"[x] missing touch bridge payload: {source}")
        shutil.copyfile(source, UPSTREAM / "host" / name)
    (IOS_SOURCES / "hle_binding_obs.c").unlink(missing_ok=True)

    replace(
        UPSTREAM / "host/dm.h",
        "OBS_SETLANG = 5, OBS_TARGET_RANK = 7",
        "OBS_SETLANG = 5, OBS_BINDING_GETTER = 6, OBS_TARGET_RANK = 7",
    )
    replace(
        UPSTREAM / "host/Makefile",
        "../ios/Sources/dm_touch_controls.c $(sort $(wildcard hle_*.c))",
        "../ios/Sources/dm_touch_controls.c "
        "$(sort $(wildcard ../ios/Sources/dm_touch_game_*.c)) "
        "$(sort $(wildcard hle_*.c))",
    )
    # The upstream bridge's D2R gate address/word does not match the local D3 image.
    # Keep the Phase 1 parser compiled, but do not emit a runtime gate until the D3
    # getter site is reverse-engineered; attach() will report the missing gate.

    required = [
        IOS_SOURCES / "dm_touch_game_bridge.c",
        IOS_SOURCES / "dm_touch_game_state.h",
        UPSTREAM / "host/hle_binding_obs.c",
    ]
    missing = [str(p) for p in required if not p.is_file()]
    if missing:
        raise SystemExit("[x] touch bridge install incomplete: " + ", ".join(missing))
    print("[touch-bridge] installed: parser bridge and attach diagnostics (D3 gate pending)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
