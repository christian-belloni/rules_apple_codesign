# Changelog

## 1.0.3 (2026-12-23)

- `codesign_toolchain` also exposes `codesign_runfiles`, the wrapper target's runfiles: `FilesToRunProvider` alone does not expose them in Bazel 9, so rules consuming the wrapper could not find its Python entry point or rcodesign data
- The wrapper binaries no longer rely on implicit `__init__.py` creation

## 1.0.2 (2026-12-21)

- Map platform triples to the rcodesign assets upstream actually publishes (Linux musl, Windows MSVC)
- Copy or chmod the downloaded binary based on the host OS, so every per-platform repository can be fetched from any host

## 1.0.1 (2026-12-21)

- The `rcodesign` binary is selected for the execution platform (macOS, Linux or Windows, arm64 or x86_64), so remote execution never runs a foreign binary
- One `rcodesign_<triple>` repository per supported platform, plus the host repository
- Published `bzl_library` targets for downstream Stardoc builds

## 1.0.0 (2026-12-21)

- First stable release: hermetic Apple codesigning for Bazel
- `AppleSigningInfo` and `apple_signing_config` for PKCS#12 certificates, identities and password files
- `codesign` rule over files and bundles
- `codesign_toolchain` with native Apple `codesign` (macOS) and portable `rcodesign` (any host)
- Prebuilt `rcodesign` fetched by the `rcodesign` module extension
