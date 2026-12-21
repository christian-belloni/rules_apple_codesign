"""Providers for signing rules."""

visibility(["//:__pkg__", "//docs:__pkg__"])

AppleSigningInfo = provider(
    doc = "Apple codesigning credentials and parameters.",
    fields = {
        "certificate": "File: the PKCS#12 certificate.",
        "identity": "str: codesigning identity (certificate common name).",
        "keychain": "str: keychain holding the identity, or empty.",
        "password_env": "str: environment variable holding the certificate password.",
        "password_file": "File or None: password file passed as an action input.",
        "password_path": "str: path to a password file read at execution time.",
        "timestamp_url": "str: RFC3161 timestamp server, or empty.",
    },
)
