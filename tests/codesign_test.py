import os
import tempfile
import unittest

from tools.codesign import (
    notarization_problems,
    password,
    password_from_env,
    rcodesign_code_flags,
    rcodesign_details,
    rcodesign_sign_argv,
    signable_roots,
)


class SignableRootsTest(unittest.TestCase):
    def test_file_is_signed_directly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "app.pkg")
            with open(path, "wb") as f:
                f.write(b"pkg")
            self.assertEqual(signable_roots(path), [path])

    def test_bundle_is_one_entity(self):
        with tempfile.TemporaryDirectory() as directory:
            app = os.path.join(directory, "Hello.app")
            os.makedirs(app)
            self.assertEqual(signable_roots(app), [app])

    def test_payload_directory_contributes_top_level_bundles(self):
        with tempfile.TemporaryDirectory() as directory:
            payload = os.path.join(directory, "payload")
            app = os.path.join(payload, "Hello.app")
            nested = os.path.join(app, "Contents", "Frameworks", "F.framework")
            os.makedirs(nested)
            self.assertEqual(signable_roots(payload), [app])


class RcodesignArgvTest(unittest.TestCase):
    def test_sign_file_to_output(self):
        self.assertEqual(
            rcodesign_sign_argv("rcodesign", "App.app", "out/App.app", "cert.p12", "pw", ""),
            [
                "rcodesign", "sign",
                "--p12-file", "cert.p12",
                "--p12-password-file", "pw",
                "App.app", "out/App.app",
            ],
        )

    def test_sign_bundle_in_place(self):
        self.assertEqual(
            rcodesign_sign_argv("rcodesign", "App.app", "", "", "", ""),
            ["rcodesign", "sign", "App.app"],
        )

    def test_adhoc_sign_omits_certificate(self):
        self.assertEqual(
            rcodesign_sign_argv(
                "rcodesign", "App.app", "", "", "", "", "", ["--code-signature-flags", "runtime"]
            ),
            ["rcodesign", "sign", "--code-signature-flags", "runtime", "App.app"],
        )

    def test_entitlements_and_timestamp(self):
        argv = rcodesign_sign_argv("rcodesign", "in", "out", "", "", "e.plist", "none")
        self.assertIn("--entitlements-xml-file", argv)
        self.assertIn("--timestamp-url", argv)
        self.assertEqual(argv[-1], "out")

    def test_code_flags(self):
        # Installer packages are archive-signed without code flags.
        self.assertEqual(rcodesign_code_flags("App.pkg", True), [])
        self.assertEqual(rcodesign_code_flags("App.pkg", False), [])
        # Plain signing enables the hardened runtime.
        self.assertEqual(
            rcodesign_code_flags("App.app", False),
            ["--code-signature-flags", "runtime"],
        )
        # Notarization mode hardens every nested Mach-O.
        self.assertEqual(rcodesign_code_flags("App.app", True), ["--for-notarization"])


class PasswordTest(unittest.TestCase):
    def test_password_from_env(self):
        self.assertEqual(password_from_env("", {}), "")
        self.assertEqual(password_from_env("PW", {"PW": "secret"}), "secret")
        with self.assertRaises(SystemExit):
            password_from_env("MISSING", {})

    def test_password_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "pw")
            with open(path, "w") as f:
                f.write("secret\n")
            self.assertEqual(password(path, "MISSING", {}), "secret")

    def test_password_falls_back_to_env(self):
        self.assertEqual(password("", "PW", {"PW": "secret"}), "secret")


class RcodesignDetailsTest(unittest.TestCase):
    def test_rcodesign_details(self):
        details = rcodesign_details(
            "          flags: CodeSignatureFlags(RUNTIME)\n"
            "            attributes:\n"
            "            - 1.2.840.113549.1.9.3\n"
            "            time_stamp_token:\n"
            "              - subject: CN=Timestamp Signer ST01, O=Apple Inc., C=US\n"
            "          certificates:\n"
            "          - subject: CN=Developer ID Certification Authority, OU=Apple\n"
            "          - subject: 'CN=Developer ID Application: Example (TEAM), O=Example'\n"
        )
        self.assertTrue(details["runtime"])
        self.assertTrue(details["timestamp"])
        self.assertEqual(details["authority"], "Developer ID Application: Example (TEAM)")
        self.assertEqual(notarization_problems(details), [])

    def test_rcodesign_details_installer(self):
        details = rcodesign_details(
            "          - subject: 'CN=Developer ID Installer: Example (TEAM), O=Example'\n"
        )
        self.assertEqual(details["authority"], "Developer ID Installer: Example (TEAM)")

    def test_rcodesign_details_missing_everything(self):
        details = rcodesign_details("          flags: CodeSignatureFlags(0x0)\n")
        self.assertFalse(details["adhoc"])
        self.assertFalse(details["runtime"])
        self.assertFalse(details["timestamp"])
        self.assertEqual(details["authority"], "")

    def test_rcodesign_details_adhoc(self):
        details = rcodesign_details("          flags: CodeSignatureFlags(ADHOC)\n")
        self.assertTrue(details["adhoc"])


if __name__ == "__main__":
    unittest.main()
