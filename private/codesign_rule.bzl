"""The generic `codesign` rule."""

load("//private:providers.bzl", "SigningInfo")
load("//private:toolchain.bzl", "CODESIGN_TOOLCHAIN_TYPE")

visibility(["//:__pkg__", "//docs:__pkg__"])

def _codesign_impl(ctx):
    signing = ctx.attr.signing[SigningInfo]
    source = ctx.file.src

    extension = "." + source.extension if source.extension else ""
    output_name = ctx.attr.output or (ctx.label.name + extension)
    out = ctx.actions.declare_file(output_name)

    args = ctx.actions.args()
    args.add("--input", source)
    args.add("--output", out)
    if signing.identity:
        args.add("--identity", signing.identity)
    inputs = [source]
    if signing.certificate:
        args.add("--certificate", signing.certificate)
        inputs.append(signing.certificate)
    if signing.password_path:
        args.add("--password-path", signing.password_path)
    if signing.password_file:
        inputs.append(signing.password_file)
    if signing.password_env:
        args.add("--password-env", signing.password_env)
    if signing.extra.get("keychain"):
        args.add("--keychain", signing.extra["keychain"])
    if signing.timestamp_url:
        args.add("--timestamp-url", signing.timestamp_url)
    if ctx.attr.notarization:
        args.add("--notarization")
    if ctx.file.entitlements:
        args.add("--entitlements", ctx.file.entitlements)
        inputs.append(ctx.file.entitlements)

    ctx.actions.run(
        inputs = inputs,
        executable = ctx.toolchains[CODESIGN_TOOLCHAIN_TYPE].codesign,
        arguments = [args],
        outputs = [out],
        mnemonic = "Codesign",
        # Certificates must not reach a remote or disk cache.
        execution_requirements = {
            "no-cache": "1",
            "no-remote": "1",
        },
        use_default_shell_env = True,
        progress_message = "Signing %{label}",
    )

    return [DefaultInfo(files = depset([out]))]

codesign = rule(
    implementation = _codesign_impl,
    attrs = {
        "entitlements": attr.label(
            allow_single_file = True,
            doc = "Optional entitlements plist to embed.",
        ),
        "notarization": attr.bool(
            doc = "Prepare the signature for notarization (hardened runtime).",
        ),
        "output": attr.string(
            doc = "Output file name; defaults to the target name plus the source extension.",
        ),
        "signing": attr.label(
            doc = "Signing credentials.",
            mandatory = True,
            providers = [SigningInfo],
        ),
        "src": attr.label(
            allow_single_file = True,
            doc = "The artifact to sign (a file or a bundle directory).",
            mandatory = True,
        ),
    },
    doc = "Signs an artifact with the codesign toolchain.",
    toolchains = [CODESIGN_TOOLCHAIN_TYPE],
)
