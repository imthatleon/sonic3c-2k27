# Sonic the Hedgehog 3 Complete 2K27

A patch-only Sega Genesis / Mega Drive enhancement project based on Sonic 3 Complete v130810. Unofficial fan project; not affiliated with Sega or the original mod developers.

## Development status

Pre-release, milestone v0.1.0. Genteel is the intended headless testing emulator. No gameplay change is considered verified until tested.

## Base ROM

Supply your own legally obtained copy of Sonic 3 Complete v130810 locally as `roms/Sonic3C.bin` (3,932,160 bytes). Expected SHA-256: `4e61f34b203a71586f24ad0628f4f668849e30a57e38e7d5288818511c93d42b`. Do not commit ROMs, savestates, or extracted game assets. Public CI uses an original synthetic test ROM only.

## Roadmap

- v0.1.0: build Genteel, synthetic-ROM smoke test and patch tools.
- v0.2.0: Tails flight cancellation and Sonic 3 ending theme during Launch Base Act 2 score tally; preserve the subsequent transition.
- v0.3.0: Drop Dash and directional Hyper Sonic dash.
- v0.4.0: upgradable elemental shields, optional shield retention, falling monitors, signpost monitor hints, optional Lava Reef Act 2 boss health reduction.
- v0.5.0: Knuckles & Tails campaign.
- v0.9.0: regression and hardware compatibility testing.
- v1.0.0: stable patch release.

All items are planned unless explicitly marked verified. Verify the original game behavior and exact A.I.R. mechanics before implementing each item. Retain existing Complete options and save compatibility where feasible.

## Testing

See `.github/workflows/ci.yml` and the Actions tab once configured. Public build artifacts must not contain commercial ROM data. Game-specific tests will require a local or privately provisioned runner with the supplied ROM.
