load("//private:toolchain.bzl", "declare_codesign_toolchain")

package(default_visibility = ["//visibility:public"])

# Apple's codesign, only on a macOS execution platform.
declare_codesign_toolchain(
    name = "native",
    codesign = "//tools:native",
    exec_compatible_with = ["@platforms//os:macos"],
)

# rcodesign, on any host.
declare_codesign_toolchain(
    name = "portable",
    codesign = "//tools:portable",
)
