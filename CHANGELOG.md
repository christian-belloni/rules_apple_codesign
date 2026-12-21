# Changelog

## 1.0.0 (2026-12-21)

- First stable release: hermetic Apple codesigning for Bazel
- `AppleSigningInfo` and `apple_signing_config` for PKCS#12 certificates, identities and password files
- `codesign` rule over files and bundles
- `codesign_toolchain` with native Apple `codesign` (macOS) and portable `rcodesign` (any host)
- Prebuilt `rcodesign` fetched by the `rcodesign` module extension
