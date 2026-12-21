<!-- Generated with Stardoc: http://skydoc.bazel.build -->

Apple codesigning configuration.

<a id="apple_signing_config"></a>

## apple_signing_config

<pre>
load("@rules_apple_codesign//:signing.bzl", "apple_signing_config")

apple_signing_config(<a href="#apple_signing_config-name">name</a>, <a href="#apple_signing_config-certificate">certificate</a>, <a href="#apple_signing_config-identity">identity</a>, <a href="#apple_signing_config-keychain">keychain</a>, <a href="#apple_signing_config-password_env">password_env</a>, <a href="#apple_signing_config-password_file">password_file</a>,
                     <a href="#apple_signing_config-password_path">password_path</a>, <a href="#apple_signing_config-timestamp_url">timestamp_url</a>)
</pre>

Declares signing credentials (certificate, identity and password source).

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="apple_signing_config-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="apple_signing_config-certificate"></a>certificate |  PKCS#12 certificate or platform key material. Omit to use the keychain.   | <a href="https://bazel.build/concepts/labels">Label</a> | optional |  `None`  |
| <a id="apple_signing_config-identity"></a>identity |  Signing identity, e.g. the certificate subject common name.   | String | optional |  `""`  |
| <a id="apple_signing_config-keychain"></a>keychain |  Keychain holding the identity; the default search list when empty.   | String | optional |  `""`  |
| <a id="apple_signing_config-password_env"></a>password_env |  Environment variable holding the certificate password. Pass it with --action_env.   | String | optional |  `"SIGNING_CERT_PASSWORD"`  |
| <a id="apple_signing_config-password_file"></a>password_file |  Password file passed as an action input (e.g. from the secret store); overrides password_path.   | <a href="https://bazel.build/concepts/labels">Label</a> | optional |  `None`  |
| <a id="apple_signing_config-password_path"></a>password_path |  Path to a password file read at execution time; overrides the global flag.   | String | optional |  `""`  |
| <a id="apple_signing_config-timestamp_url"></a>timestamp_url |  RFC3161 timestamp server, where supported. No default.   | String | optional |  `""`  |


