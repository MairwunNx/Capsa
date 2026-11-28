# Security policy

## Supported versions

Capsa is a preview until `1.0.0`. Only the newest release gets security fixes, so update before you report.

## Report a vulnerability

Don’t open a public issue. Report it privately on GitHub: [Report a vulnerability](https://github.com/MairwunNx/Capsa/security/advisories/new), or the Security tab → Report a vulnerability. Only you and I see the report.

Tell me:

- The version of Capsa and the platform: Android, iOS, macOS, or the JVM.
- What an attacker gains, and what they need for it.
- The steps or a small project that shows it.

I answer in the advisory, fix the issue in a private fork, and release a patch. Then I publish the advisory and credit you, unless you ask me not to.

## What counts

- The libraries on Maven Central: `capsa-core`, `capsa-host`, `capsa-viewmodel`, `capsa-compose`, `capsa-test`, `capsa-viewmodel-test`, `capsa-detekt`, and `capsa-bom`.
- The plugin and the skills for coding agents in `plugins/capsa/`, and the install script `tools/install-skills.sh`: a skill that leads an agent to leak data or run something you didn’t ask for is a vulnerability.
- The workflows in `.github/workflows/`.

A bug in an app that uses Capsa belongs to that app, unless Capsa causes it.
