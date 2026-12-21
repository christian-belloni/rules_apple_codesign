# Toolchains

`rules_apple_codesign` declares the `apple_codesign_toolchain_type` with one
field, `codesign` (the wrapper executable).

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

The portable backend downloads a prebuilt `rcodesign` through the `rcodesign`
module extension (see `extensions.bzl`). `@rules_apple_codesign//:rcodesign`
re-exports the binary for rules that need it directly (for example stapling).
