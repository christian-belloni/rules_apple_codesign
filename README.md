# rules_apple_codesign

[![CI](https://github.com/christian-belloni/rules_apple_codesign/actions/workflows/ci.yaml/badge.svg)](https://github.com/christian-belloni/rules_apple_codesign/actions/workflows/ci.yaml)

Hermetic Apple codesigning for Bazel: a normalized wrapper over the portable
`rcodesign` (apple-codesign), a toolchain for it, and the Apple signing
configuration (`AppleSigningInfo`/`apple_signing_config`). The module signs
Apple artifacts only; Android and Windows signers live in the consuming
ruleset.

The portable backend is the only backend and runs on every host, including
macOS. Apple's native `codesign`/`productsign` and keychain identities are not
used.

The wrapper handles bundles and nested code, PKCS#12 certificates with
password files, entitlements, notarization flags and signature verification.
It runs through [rcodesign](https://crates.io/crates/apple-codesign) on every
host, including macOS.

## Setup

```starlark
# MODULE.bazel
bazel_dep(name = "rules_apple_codesign", version = "2.0.0")
```

The module registers the portable toolchain on every host:

```starlark
register_toolchains("@rules_apple_codesign//toolchains:portable")
```

## Signing configuration

```starlark
load("@rules_apple_codesign//:signing.bzl", "apple_signing_config")

apple_signing_config(
    name = "app_signing",
    certificate = "signing/test.p12",
    password_file = "signing/password",
)
```

Passwords come from a file read at execution time (`password_file` /
`password_path`, preferred) or from the environment variable named by
`password_env`. They never appear in argv. Omitting `certificate` produces an
ad-hoc signature.

## Signing an artifact

```starlark
load("@rules_apple_codesign//:codesign.bzl", "codesign")

codesign(
    name = "signed",
    src = ":artifact",
    signing = ":app_signing",
    entitlements = "app.entitlements",
)
```

`src` can be a file or a bundle directory. The output is a signed copy; the
action is `no-cache`/`no-remote` so certificates never reach a cache.

## Providers

`AppleSigningInfo` (from `@rules_apple_codesign//:providers.bzl`) is the
contract between Apple credential rules and the Apple signer. Documented
fields are stable.

## Documentation

- [Codesign rule](docs/codesign.md)
- [Apple signing configuration](docs/signing.md)
- [Apple providers](docs/providers.md)
- [Toolchains](docs/toolchains.md)

## License

MIT. See [LICENSE](LICENSE).
