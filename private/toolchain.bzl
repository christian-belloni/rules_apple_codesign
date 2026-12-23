"""The Apple codesign toolchain."""

visibility(["//:__pkg__", "//docs:__pkg__", "//toolchains:__pkg__"])

CODESIGN_TOOLCHAIN_TYPE = Label("//:codesign_toolchain_type")

def _codesign_toolchain_impl(ctx):
    codesign = ctx.attr.codesign[DefaultInfo]
    return [platform_common.ToolchainInfo(
        codesign = codesign.files_to_run,
        codesign_runfiles = codesign.default_runfiles,
    )]

codesign_toolchain = rule(
    implementation = _codesign_toolchain_impl,
    attrs = {
        "codesign": attr.label(
            cfg = "exec",
            doc = "The codesign wrapper executable.",
            executable = True,
            mandatory = True,
        ),
    },
    doc = "Provides the codesign wrapper.",
)

def declare_codesign_toolchain(name, exec_compatible_with = [], tags = [], **kwargs):
    """Declares a `codesign_toolchain` and its `toolchain()` target.

    Args:
        name: Name of the resulting `toolchain` target.
        exec_compatible_with: Constraints on the execution platform; pass
            `["@platforms//os:macos"]` for the native backend.
        tags: Tags for the toolchain targets, e.g. `["manual"]` for prebuilt binaries.
        **kwargs: Forwarded to `codesign_toolchain`.
    """
    impl_name = name + "_impl"
    codesign_toolchain(name = impl_name, tags = tags, **kwargs)
    native.toolchain(
        name = name,
        exec_compatible_with = exec_compatible_with,
        tags = tags,
        toolchain = ":" + impl_name,
        toolchain_type = CODESIGN_TOOLCHAIN_TYPE,
    )
