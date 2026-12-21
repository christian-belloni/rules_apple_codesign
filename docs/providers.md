<!-- Generated with Stardoc: http://skydoc.bazel.build -->

Providers for Apple codesigning rules.

<a id="AppleSigningInfo"></a>

## AppleSigningInfo

<pre>
load("@rules_apple_codesign//:providers.bzl", "AppleSigningInfo")

AppleSigningInfo(<a href="#AppleSigningInfo-certificate">certificate</a>, <a href="#AppleSigningInfo-identity">identity</a>, <a href="#AppleSigningInfo-keychain">keychain</a>, <a href="#AppleSigningInfo-password_env">password_env</a>, <a href="#AppleSigningInfo-password_file">password_file</a>, <a href="#AppleSigningInfo-password_path">password_path</a>,
                 <a href="#AppleSigningInfo-timestamp_url">timestamp_url</a>)
</pre>

Apple codesigning credentials and parameters.

**FIELDS**

| Name  | Description |
| :------------- | :------------- |
| <a id="AppleSigningInfo-certificate"></a>certificate |  File: the PKCS#12 certificate.    |
| <a id="AppleSigningInfo-identity"></a>identity |  str: codesigning identity (certificate common name).    |
| <a id="AppleSigningInfo-keychain"></a>keychain |  str: keychain holding the identity, or empty.    |
| <a id="AppleSigningInfo-password_env"></a>password_env |  str: environment variable holding the certificate password.    |
| <a id="AppleSigningInfo-password_file"></a>password_file |  File or None: password file passed as an action input.    |
| <a id="AppleSigningInfo-password_path"></a>password_path |  str: path to a password file read at execution time.    |
| <a id="AppleSigningInfo-timestamp_url"></a>timestamp_url |  str: RFC3161 timestamp server, or empty.    |


