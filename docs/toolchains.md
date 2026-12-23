# Toolchains

`rules_apple_codesign` declares the `apple_codesign_toolchain_type` with two
fields: `codesign` (the wrapper's `FilesToRunProvider`) and
`codesign_runfiles` (the wrapper target's runfiles: the Python entry point, its
dependencies and the rcodesign data). Rules that run the wrapper declare the
latter as inputs; `FilesToRunProvider` alone does not expose them in Bazel 9.

Two toolchains are declared in `//toolchains`:

| Target | Backend | Execution platform |
| :-- | :-- | :-- |
| `//toolchains:native` | Apple `codesign` | macOS only |
| `//toolchains:portable` | `rcodesign` | any host |

`MODULE.bazel` registers both, so macOS resolves the native one and other
hosts the portable one. Register one explicitly from the root module to force a
variant:

```starlark
register_toolchains("@rules_apple_codesign//toolchains:portable")
```

The portable backend downloads prebuilt `rcodesign` binaries through the
`rcodesign` module extension (see `extensions.bzl`): one repository per
supported platform (`rcodesign_<triple>`) plus the host repository. The
`//tools:portable` launcher and the public `@rules_apple_codesign//:rcodesign`
alias `select()` the binary matching the **execution** platform, so remote
execution never runs a foreign binary.
