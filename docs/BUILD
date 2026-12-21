load("@bazel_skylib//:bzl_library.bzl", "bzl_library")
load("@stardoc//stardoc:stardoc.bzl", "stardoc")

bzl_library(
    name = "codesign",
    srcs = ["//:codesign.bzl"],
    deps = [":private_rules"],
)

bzl_library(
    name = "signing",
    srcs = ["//:signing.bzl"],
    deps = [":private_rules"],
)

bzl_library(
    name = "providers",
    srcs = ["//:providers.bzl"],
    deps = [":private_rules"],
)

bzl_library(
    name = "private_rules",
    srcs = [
        "//private:codesign_rule.bzl",
        "//private:providers.bzl",
        "//private:signing.bzl",
        "//private:toolchain.bzl",
    ],
    deps = ["@bazel_skylib//rules:common_settings"],
)

stardoc(
    name = "codesign_doc",
    out = "codesign.md",
    input = "//:codesign.bzl",
    deps = [":codesign"],
)

stardoc(
    name = "signing_doc",
    out = "signing.md",
    input = "//:signing.bzl",
    deps = [":signing"],
)

stardoc(
    name = "providers_doc",
    out = "providers.md",
    input = "//:providers.bzl",
    deps = [":providers"],
)
