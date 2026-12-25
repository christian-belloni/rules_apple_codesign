load("//private:toolchain.bzl", "declare_codesign_toolchain")

package(default_visibility = ["//visibility:public"])

# rcodesign, on any host (including macOS).
declare_codesign_toolchain(
    name = "portable",
    codesign = "//tools:portable",
)
