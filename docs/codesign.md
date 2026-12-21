<!-- Generated with Stardoc: http://skydoc.bazel.build -->

Apple codesigning rules.

<a id="codesign"></a>

## codesign

<pre>
load("@rules_apple_codesign//:codesign.bzl", "codesign")

codesign(<a href="#codesign-name">name</a>, <a href="#codesign-src">src</a>, <a href="#codesign-entitlements">entitlements</a>, <a href="#codesign-notarization">notarization</a>, <a href="#codesign-output">output</a>, <a href="#codesign-signing">signing</a>)
</pre>

Signs an artifact with the codesign toolchain.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="codesign-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="codesign-src"></a>src |  The artifact to sign (a file or a bundle directory).   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="codesign-entitlements"></a>entitlements |  Optional entitlements plist to embed.   | <a href="https://bazel.build/concepts/labels">Label</a> | optional |  `None`  |
| <a id="codesign-notarization"></a>notarization |  Prepare the signature for notarization (hardened runtime).   | Boolean | optional |  `False`  |
| <a id="codesign-output"></a>output |  Output file name; defaults to the target name plus the source extension.   | String | optional |  `""`  |
| <a id="codesign-signing"></a>signing |  Signing credentials.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |


