"""Module extension for the prebuilt rcodesign binary."""

load("//private:rcodesign_repository.bzl", "rcodesign_binary_repository")

visibility(["//:__pkg__"])

_rcodesign_tag = tag_class(
    attrs = {
        "name": attr.string(
            doc = "Repository name to generate.",
            default = "rcodesign",
        ),
        "sha256s": attr.string_dict(
            doc = "Optional SHA-256 of the archive, keyed by host triple.",
        ),
        "triple": attr.string(
            doc = "Override the detected host triple (for testing).",
        ),
        "url_template": attr.string(
            doc = "URL template with {version}, {triple} and {ext} placeholders.",
        ),
        "urls": attr.string_dict(
            doc = "Optional archive URL, keyed by host triple.",
        ),
        "version": attr.string(
            doc = "apple-codesign release version, e.g. 0.29.0.",
        ),
    },
    doc = "Downloads a prebuilt rcodesign for the host.",
)

def _rcodesign_extension_impl(mctx):
    for module in mctx.modules:
        for tag in module.tags.toolchain:
            rcodesign_binary_repository(
                name = tag.name,
                sha256s = tag.sha256s,
                triple = tag.triple,
                url_template = tag.url_template,
                urls = tag.urls,
                version = tag.version,
            )

rcodesign = module_extension(
    implementation = _rcodesign_extension_impl,
    tag_classes = {"toolchain": _rcodesign_tag},
    doc = "Provides a prebuilt rcodesign for the host platform.",
)
