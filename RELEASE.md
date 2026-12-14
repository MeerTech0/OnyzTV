# Building and publishing releases

The GitHub Actions release workflow rebuilds branded Android, Linux, Windows, and LG webOS packages from the selected upstream release. Dispatch `Release OnyzTV` to build downloadable workflow artifacts, or push a tag named `onyztv-v<version>` (for example `onyztv-v1.1.4`) to publish a GitHub Release.

## Android signing setup (required)

Android APKs must keep the same private signing key between versions so users can update in place. Never commit the keystore or its password. Configure these **repository Actions secrets** before dispatching or tagging a release:

- `ANDROID_KEYSTORE_BASE64`: base64-encoded JKS or PKCS#12 keystore.
- `ANDROID_KEYSTORE_PASSWORD`: store password.
- `ANDROID_KEY_ALIAS`: signing key alias.
- `ANDROID_KEY_PASSWORD`: key password.

To prepare the encoded file locally, run `base64 -w0 /path/to/onyztv-release.jks` (on macOS use `base64 < /path/to/onyztv-release.jks | tr -d '\n'`) and paste its output into the secret value in GitHub Settings → Secrets and variables → Actions. Upload passwords there as separate secrets. Do not put signing material in commits, release assets, issue comments, or chat.

To add Android APKs to the existing `onyztv-v1.1.4` release after configuring the secrets, run the `Release OnyzTV` workflow manually with `upstream_version=1.1.4` and `publish_tag=onyztv-v1.1.4`.

The first keystore was mistakenly committed to the public repository history and is compromised. Do not reuse it. Generate a new keystore for the Actions secrets. APKs signed with the replacement key cannot update any installation signed by the exposed key; those users will need to uninstall the old app before installing the newly signed one.

Samsung Tizen packages are not produced by this workflow because those packages require a device/user-specific Samsung signing certificate. Apple artifacts are also not included in this first automated release workflow.
