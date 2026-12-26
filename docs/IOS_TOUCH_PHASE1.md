# iOS touch Phase 1 status

The upstream `dm_touch_game_*` bridge and snapshot parser are now installed into the
pinned nxnative tree by `tools/install_touch_bridge.py`. The installer also adds those
sources to the host Makefile and the iOS target, so local builds and GitHub Actions use
the same source list.

The upstream binding-gate record is still D2R data. Against the local Diablo III
`main` build `2607a74f5df7754cc0357b5df7e49693`, the recorded D2R UI bus site
`0xb1dc60` contains `aa1e03e0`, while the recorded binding site `0x43ecc8` contains
`aa1703e2` rather than the upstream word. To avoid injecting a bad branch, this commit
installs the parser without an OBS gate; `dm_touch_game_attach()` reports the missing
gate at boot. The next reverse-engineering task is to locate the D3 getter site and
derive its PRE-ldr word, then re-enable OBS 6.

The GitHub Actions shell build produces a game-content-free build input. It verifies
compilation and packaging, but a playable test package still needs local game files with
`tools/dr3_pack.py`.
