# Publishing III Beta on GitHub

The Git root is this re3beta directory, not the parent workspace. Publish engine sources, utils, documentation and beta-assets with its manifest. Keep original GTA III data, beta-assets/sources, builds, saves and personal settings out of version control. Reconstructed assets in artifacts must not replace the verified original-data patches.

Check `git remote -v` and the remote history before integrating existing commits. The intended origin is FulGerNet/III-beta; upstream retains the Hezkore fork. If a fresh checkout still uses Hezkore as origin and has no upstream, use:

```powershell
git remote rename origin upstream
git remote add origin https://github.com/FulGerNet/III-beta.git
git fetch origin
```

Check git status and include integration sources, utilities, documentation, manifest and required bundled payloads in the chosen branch. Keep branch naming consistent with the remote. Preserve remote history rather than force-pushing over it.

README.md, CREDITS.md and gta3betalogo_real.png belong at the repository root. Asset preparation is documented in the README and docs/beta-options.md. Build outputs do not belong in source commits. Prepare release archives separately and retain source attribution and license notices.

For 0.3.0, complete the packed Blender texture/statue/installer checks before committing. After the commit, reconfigure and rebuild so the embedded Git revision matches that commit, then stage the clean ZIP from that revision. Include installer.md and the final integration reports. Preserve the previous local candidate before regenerating the same version; do not silently reuse a stale staging folder. Commit/push and local ZIP creation do not create or publish a GitHub Release automatically.
