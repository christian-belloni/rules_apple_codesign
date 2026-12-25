#!/usr/bin/env python3
"""Signs and verifies Apple code through the portable rcodesign backend.

The packaging toolchain points at a launcher that fixes the backend, so rules
only ever see this CLI:

    codesign --input <path> --output <path>
             [--certificate <p12>] [--password-path <file> | --password-env <VAR>]
             [--entitlements <plist>] [--timestamp-url <url|none>]
             [--notarization] [--verify [signature|notarization]] [--stamp <file>]

Passwords are read at execution time from a file (`--password-path`, the
preferred source) or from the environment variable named by
`--password-env`; they never appear in the wrapper's argv. Without a
certificate the signature is ad-hoc (rcodesign's default).
"""

import argparse
import os
import subprocess
import sys
import tempfile

from tools.payload import copy

_BUNDLE_SUFFIXES = (".app", ".appex", ".bundle", ".framework", ".xpc")

# Apple timestamp token attribute in CMS signatures. rcodesign prints the
# attributes of each signer as dotted OIDs.
_APPLE_TIMESTAMP_OID = "1.2.840.113549.1.9.16.2.14"


def find_rcodesign():
    """Returns the rcodesign binary from the runfiles tree or $RCODESIGN."""
    override = os.environ.get("RCODESIGN")
    if override:
        return override
    try:
        from python.runfiles import runfiles
    except ImportError:
        runfiles = None
    if runfiles:
        resolver = runfiles.Create()
        repositories = [
            "rcodesign",
            "rcodesign_aarch64_apple_darwin",
            "rcodesign_aarch64_unknown_linux_gnu",
            "rcodesign_x86_64_apple_darwin",
            "rcodesign_x86_64_pc_windows_gnullvm",
            "rcodesign_x86_64_unknown_linux_gnu",
        ]
        for repository in repositories:
            for name in ["bin/rcodesign", "bin/rcodesign.exe"]:
                location = resolver.Rlocation(repository + "/" + name)
                if location and os.path.exists(location):
                    return location
    raise SystemExit("cannot locate the rcodesign binary; set $RCODESIGN")


_MACHO_MAGIC = [
    b"\xca\xfe\xba\xbe",
    b"\xce\xfa\xed\xfe",
    b"\xcf\xfa\xed\xfe",
    b"\xfe\xed\xfa\xce",
    b"\xfe\xed\xfa\xcf",
]


def is_macho(path):
    """Returns whether the file starts with a Mach-O magic number."""
    try:
        with open(path, "rb") as f:
            return f.read(4) in _MACHO_MAGIC
    except OSError:
        return False


def macho_files(path):
    """Returns the Mach-O files at or below path."""
    if os.path.isfile(path):
        return [path] if is_macho(path) else []
    found = []
    for root, _, names in os.walk(path):
        for name in names:
            candidate = os.path.join(root, name)
            if is_macho(candidate):
                found.append(candidate)
    return found


def signable_roots(path):
    """Returns the top-level code entities to sign under path.

    A file is signed directly. A bundle is one entity, and a plain directory
    (such as an extracted package payload) contributes the bundles and
    standalone Mach-O files directly inside it.
    """
    if not os.path.isdir(path):
        return [path]
    if path.rstrip(os.sep).endswith(_BUNDLE_SUFFIXES):
        return [path]
    roots = []
    for root, directories, names in os.walk(path):
        for directory in list(directories):
            if directory.endswith(_BUNDLE_SUFFIXES):
                roots.append(os.path.join(root, directory))
                directories.remove(directory)
        for name in names:
            candidate = os.path.join(root, name)
            if is_macho(candidate):
                roots.append(candidate)
    return roots


def notarization_problems(details):
    """Returns the notarization prerequisites a signature fails."""
    problems = []
    if not details["authority"].startswith("Developer ID Application"):
        found = " (found: {})".format(details["authority"]) if details["authority"] else " (no signer certificate found)"
        problems.append("not signed with a Developer ID Application certificate" + found)
    if not details["timestamp"]:
        problems.append("missing a secure timestamp")
    if not details["runtime"]:
        problems.append("hardened runtime is not enabled")
    return problems


def _common_name(subject):
    """Returns the CN of an X.509 subject, tolerating YAML quoting."""
    for part in subject.split(","):
        part = part.strip().strip("'\"")
        if part.startswith("CN="):
            return part[3:].strip("'\"")
    return ""


# Leaf certificate names, in preference order (the timestamp signer and the CA
# certificates may appear before the code signer in rcodesign's output).
_SIGNER_PREFIXES = (
    "Developer ID Application",
    "Developer ID Installer",
    "Developer ID Kernel",
    "Apple Development",
    "Apple Distribution",
    "Mac Developer",
    "3rd Party Mac Developer",
)


def _signer(subjects):
    """Picks the leaf signing certificate's subject from a chain."""
    for prefix in _SIGNER_PREFIXES:
        for subject in subjects:
            if subject.startswith(prefix):
                return subject
    for subject in subjects:
        if "Authority" not in subject and not subject.startswith("Apple Root"):
            return subject
    return ""


def rcodesign_details(output):
    """Parses `rcodesign print-signature-info` output for notarization checks."""
    details = {"adhoc": False, "authority": "", "runtime": False, "timestamp": False}
    subjects = []
    for line in output.splitlines():
        line = line.strip()
        if line.startswith("- "):
            line = line[2:]
        if line.startswith("subject:"):
            # Subjects look like "CN=Developer ID Application: X (TEAM), O=...".
            cn = _common_name(line.split(":", 1)[1])
            if cn:
                subjects.append(cn)
        elif line.startswith("flags:"):
            if "RUNTIME" in line:
                details["runtime"] = True
            if "ADHOC" in line:
                details["adhoc"] = True
        elif line.startswith("time_stamp_token:") or line == _APPLE_TIMESTAMP_OID:
            details["timestamp"] = True
    details["authority"] = _signer(subjects)
    return details


def password_from_env(name, environ):
    """Returns the password from the named variable, failing if it is unset."""
    if not name:
        return ""
    value = environ.get(name)
    if value is None:
        raise SystemExit("environment variable {} is not set".format(name))
    return value


def password(path, env_name, environ):
    """Reads a password from a file path when given, else from the environment."""
    if path:
        with open(path) as f:
            return f.read().strip()
    return password_from_env(env_name, environ)


def rcodesign_code_flags(path, notarization):
    """Returns the rcodesign flags mirroring codesign's runtime options.

    Plain signing enables the hardened runtime (the `runtime` code signature
    flag). When the artifact is headed for notarization, rcodesign's own
    notarization mode is used instead: it enables the hardened runtime on
    every nested Mach-O (plain flags only reach the main bundle and its
    executable) and enforces the Developer ID certificate and timestamp checks
    early. Installer packages are signed as archive products and take no code
    flags.
    """
    if path.endswith(".pkg"):
        return []
    if notarization:
        return ["--for-notarization"]
    return ["--code-signature-flags", "runtime"]


def rcodesign_sign_argv(
        tool,
        path,
        output,
        certificate,
        password_path,
        entitlements,
        timestamp_url = "",
        code_flags = ()):
    """Builds a `rcodesign sign` invocation."""
    argv = [tool, "sign"]
    if certificate:
        argv += ["--p12-file", certificate, "--p12-password-file", password_path]
    argv += list(code_flags)
    if entitlements:
        argv += ["--entitlements-xml-file", entitlements]
    if timestamp_url:
        argv += ["--timestamp-url", timestamp_url]
    return argv + ([path, output] if output else [path])


def password_file(args, work):
    """Returns (path, cleanup) for rcodesign's --p12-password-file.

    rcodesign has no password-from-environment flag, so an environment
    password is staged in a private file inside the action's work directory.
    """
    if args.password_path:
        return args.password_path, lambda: None
    if not args.password_env:
        raise SystemExit("--certificate requires --password-path or --password-env")
    path = os.path.join(work, "certificate-password.txt")
    with open(path, "w") as f:
        f.write(password_from_env(args.password_env, os.environ))
    os.chmod(path, 0o600)
    return path, lambda: os.remove(path)


def rcodesign_sign(args):
    if args.notarization and args.timestamp_url == "none":
        raise SystemExit(
            "--notarization requires timestamping; remove --timestamp-url none"
        )
    tool = find_rcodesign()
    with tempfile.TemporaryDirectory() as work:
        if args.certificate:
            password_path, cleanup_password = password_file(args, work)
        else:
            password_path, cleanup_password = "", lambda: None
        try:
            # Stage a writable copy: rcodesign signs in place, and Bazel's
            # outputs (and the copies it makes of them) are read-only.
            copy(args.input, args.output)
            if os.path.isdir(args.output):
                roots = signable_roots(args.output)
            else:
                roots = [args.output]
            for root in roots:
                subprocess.run(
                    rcodesign_sign_argv(
                        tool,
                        root,
                        "",
                        args.certificate,
                        password_path,
                        args.entitlements,
                        args.timestamp_url,
                        rcodesign_code_flags(root, args.notarization),
                    ),
                    check=True,
                )
        finally:
            cleanup_password()


def rcodesign_verify_problems(path, level):
    """Returns the problems of verifying path with rcodesign."""
    tool = find_rcodesign()
    problems = []

    # rcodesign only verifies Mach-O entities, not bundles, XARs or DMGs.
    targets = [path] if is_macho(path) else macho_files(path)
    details = {}
    for target in targets:
        info = subprocess.run(
            [tool, "print-signature-info", target],
            capture_output=True,
            text=True,
        )
        if info.returncode != 0:
            problems.append("{}: cannot read the signature:\n{}".format(target, info.stderr))
            continue
        details[target] = rcodesign_details(info.stdout)
        # `rcodesign verify` cannot handle ad-hoc signatures (there is no CMS
        # blob) and is documented as buggy; structural checks still apply.
        if details[target]["adhoc"]:
            continue
        result = subprocess.run(
            [tool, "verify", target],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            problems.append("{}: rcodesign verification failed:\n{}".format(target, result.stderr))

    if level != "notarization":
        return problems

    for target, target_details in details.items():
        for problem in notarization_problems(target_details):
            problems.append("{}: {}".format(target, problem))

    if path.endswith(".pkg"):
        info = subprocess.run(
            [tool, "print-signature-info", path],
            capture_output=True,
            text=True,
        )
        authority = rcodesign_details(info.stdout)["authority"]
        if not authority.startswith("Developer ID Installer"):
            found = " (found: {})".format(authority) if authority else " (no signer certificate found)"
            problems.append("installer package is not signed with a Developer ID Installer certificate" + found)
    return problems


def verify(args):
    """Verifies the input, writing a stamp when requested."""
    problems = []
    with tempfile.TemporaryDirectory() as work:
        path = args.input
        if os.path.isdir(path):
            # Verify a materialized copy: sandboxed inputs are symlinks, which
            # codesign refuses to traverse as a bundle.
            path = os.path.join(work, os.path.basename(path.rstrip(os.sep)))
            copy(args.input, path)
        for root in signable_roots(path):
            problems += rcodesign_verify_problems(root, args.verify)
    if problems:
        raise SystemExit("\n".join(problems))
    if args.stamp:
        with open(args.stamp, "w") as f:
            f.write(args.verify + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="")
    parser.add_argument("--certificate", default="")
    parser.add_argument("--password-env", default="")
    parser.add_argument("--password-path", default="")
    parser.add_argument("--entitlements", default="")
    parser.add_argument("--timestamp-url", default="")
    parser.add_argument("--notarization", action="store_true")
    parser.add_argument("--stamp", default="")
    parser.add_argument(
        "--verify",
        nargs="?",
        const="signature",
        choices=["signature", "notarization"],
        default=None,
    )
    args = parser.parse_args(argv)

    if args.verify:
        verify(args)
        return 0
    if not args.output:
        parser.error("--output is required when signing")
    rcodesign_sign(args)
    return 0


if __name__ == "__main__":
    main()
