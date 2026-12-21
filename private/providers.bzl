"""Providers for signing rules."""

visibility(["//:__pkg__", "//docs:__pkg__"])

SigningInfo = provider(
    doc = "Signing credentials and parameters.",
    fields = {
        "certificate": "File: the signing certificate.",
        "extra": "dict: platform-specific parameters.",
        "identity": "str: certificate subject or signing identity.",
        "password_env": "str: environment variable holding the certificate password.",
        "password_file": "File or None: password file passed as an action input (from password_file).",
        "password_path": "str: path to a password file read at execution time (an input when it comes from password_file).",
        "platform": "str: windows, android or apple (informational).",
        "timestamp_url": "str: RFC3161 timestamp server, or empty.",
    },
)
