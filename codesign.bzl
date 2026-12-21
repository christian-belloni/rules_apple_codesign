"""Apple codesigning rules."""

load("//private:codesign_rule.bzl", _codesign = "codesign")
load("//private:toolchain.bzl", _CODESIGN_TOOLCHAIN_TYPE = "CODESIGN_TOOLCHAIN_TYPE")

CODESIGN_TOOLCHAIN_TYPE = _CODESIGN_TOOLCHAIN_TYPE
codesign = _codesign
