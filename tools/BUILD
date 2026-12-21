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
    main = "native.py",
    deps = [":codesign_lib"],
)

py_binary(
    name = "portable",
    srcs = ["portable.py"],
    data = ["@rcodesign"],
    main = "portable.py",
    deps = [
        ":codesign_lib",
        "@rules_python//python/runfiles",
    ],
)
