load("@rules_python//python:defs.bzl", "py_binary", "py_library")

package(default_visibility = ["//visibility:public"])

py_library(
    name = "codesign_lib",
    srcs = [
        "__init__.py",
        "codesign.py",
        "payload.py",
    ],
)

py_binary(
    name = "native",
    srcs = ["native.py"],
    # The package ships its own __init__.py; do not create an empty one.
    legacy_create_init = 0,
    main = "native.py",
    deps = [":codesign_lib"],
)

[
    config_setting(
        name = "darwin_arm64",
        constraint_values = [
            "@platforms//os:macos",
            "@platforms//cpu:aarch64",
        ],
    ),
    config_setting(
        name = "darwin_x86_64",
        constraint_values = [
            "@platforms//os:macos",
            "@platforms//cpu:x86_64",
        ],
    ),
    config_setting(
        name = "linux_arm64",
        constraint_values = [
            "@platforms//os:linux",
            "@platforms//cpu:aarch64",
        ],
    ),
    config_setting(
        name = "linux_x86_64",
        constraint_values = [
            "@platforms//os:linux",
            "@platforms//cpu:x86_64",
        ],
    ),
    config_setting(
        name = "windows_x86_64",
        constraint_values = [
            "@platforms//os:windows",
            "@platforms//cpu:x86_64",
        ],
    ),
]

py_binary(
    name = "portable",
    srcs = ["portable.py"],
    legacy_create_init = 0,
    # The toolchain executable is built in the exec configuration, so this
    # select picks the rcodesign binary of the execution platform.
    data = select({
        ":darwin_arm64": ["@rcodesign_aarch64_apple_darwin//:rcodesign"],
        ":darwin_x86_64": ["@rcodesign_x86_64_apple_darwin//:rcodesign"],
        ":linux_arm64": ["@rcodesign_aarch64_unknown_linux_gnu//:rcodesign"],
        ":linux_x86_64": ["@rcodesign_x86_64_unknown_linux_gnu//:rcodesign"],
        ":windows_x86_64": ["@rcodesign_x86_64_pc_windows_gnullvm//:rcodesign"],
        "//conditions:default": ["@rcodesign"],
    }),
    main = "portable.py",
    deps = [
        ":codesign_lib",
        "@rules_python//python/runfiles",
    ],
)
