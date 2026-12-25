# Toolchains

`rules_apple_codesign` declares the `apple_codesign_toolchain_type` with two
fields: `codesign` (the wrapper's `FilesToRunProvider`) and
`codesign_runfiles` (the wrapper target's runfiles: the Python entry point, its
dependencies and the rcodesign data). Rules that run the wrapper declare the
latter as inputs; `FilesToRunProvider` alone does not expose them in Bazel 9.

One toolchain is declared in `//toolchains`:

| Target | Backend | Execution platform |
| :-- | :-- | :-- |
| `//toolchains:portable` | `rcodesign` | any host, including macOS |

`MODULE.bazel` registers the portable toolchain. Apple's native `codesign` and
`productsign` backend is not provided.

The portable backend downloads prebuilt `rcodesign` binaries through the
`rcodesign` module extension (see `extensions.bzl`): one repository per
supported platform (`rcodesign_<triple>`) plus the host repository. The
`//tools:portable` launcher and the public `@rules_apple_codesign//:rcodesign`
alias `select()` the binary matching the **execution** platform, so remote
execution never runs a foreign binary.
