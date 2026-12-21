"""Apple codesigning configuration."""

load("//private:signing.bzl", _apple_signing_config = "apple_signing_config")

apple_signing_config = _apple_signing_config
