# Contributing to Capsa

Capsa is a preview until `1.0.0`, so your reports and pull requests shape its API. This page tells you how to build it, check it, and send a change.

## Before you start

- **A question** goes to [Discussions](https://github.com/MairwunNx/Capsa/discussions), where the answer helps the next reader too.
- **A bug fix** goes straight to a pull request. Add a test that fails without the fix.
- **A new feature or an API change** starts with a [feature request](https://github.com/MairwunNx/Capsa/issues/new?template=feature_request.yml). Each public declaration stays with users for years, so we agree on the shape before you write the code.
- **A change to the rules** of Capability Slice Architecture goes to [the specification](https://github.com/MairwunNx/Capability-Slice-Architecture/blob/master/CONTRIBUTING.md) first. Capsa follows every rule of CSA, and when the two disagree, CSA wins.
- **The wiki** doesn’t take pull requests. Open an issue with the page and the text you propose, and I change the page.
- **A vulnerability** never goes into a public issue: [SECURITY.md](SECURITY.md) tells you where to send it.

## Build

You need a JDK 17 or newer to run Gradle and the Android SDK, found through `ANDROID_HOME` or `sdk.dir` in `kotlin/local.properties`. Gradle downloads the JDK of the toolchain on its own. The iOS and macOS targets build only on macOS with the full Xcode: `xcodebuild -version` must work.

Open the repository root in IntelliJ IDEA or Android Studio, not `kotlin/`. The IDE imports the Gradle build from `kotlin/` and takes the shared code style.

## Check

Run every command in `kotlin/`:

| Command | What it does |
|---|---|
| `./gradlew build` | Everything: every target, every test, detekt, ktlint, the public API check, and the coverage bound. A pull request needs it green |
| `./gradlew jvmTest` | The tests on the JVM, the fastest loop while you work |
| `./gradlew macosArm64Test` | The Kotlin/Native tests, on macOS |
| `./gradlew detekt ktlintCheck` | The linters alone. `./gradlew ktlintFormat` fixes the formatting |
| `./gradlew apiDump` | Writes the public API into each module’s `api/` folder. Run it after you change the API on purpose and commit the dumps with the change |
| `./gradlew :capsa-benchmarks:smokeBenchmark` | One short iteration of every benchmark: they still compile and run |

A change for speed shows numbers. Run `./gradlew :capsa-benchmarks:jvmGcBenchmark` before and after the change, compare them with `python3 tools/bench_compare.py`, and put both tables into the pull request. [Build and check](CLAUDE.md#build-and-check) and [Benchmarks](CLAUDE.md#benchmarks) in CLAUDE.md go deeper.

A change to the skills in `plugins/capsa/` runs `npx @mairwunnx/ctxray test --layer L1-L5` from the repository root.

## Code

- Every module builds in explicit API mode: each public declaration states its visibility and its type, and carries KDoc.
- Identifiers, KDoc, error messages, and test names are in English. A test name in `commonTest` holds no commas or other special characters: Kotlin/Native refuses them.
- Kotlin uses 4 spaces, lines stay within 186 columns. `.editorconfig` holds the rest.
- Examples use domains anyone knows: a counter, a search, a like, a timer, a form.

## Commits

A commit message reads `type(scope): short summary`: English, lower case, up to 72 characters. The types are `feat`, `fix`, `docs`, `test`, `build`, `ci`, `chore`, `refactor`, and `perf`. The body is one or two short lines or nothing.

```text
fix(core): a cancelled work drops its late signal
```

One logical change goes into one commit, and each commit builds.

## Pull requests

Keep a pull request to one topic and fill in its template. A change that users notice gets an item in [CHANGELOG.md](CHANGELOG.md): add it to the top section while that version isn’t released yet, otherwise write the item into the pull request, and I place it at release. Each item starts with an emoji and a **bold** phrase about what the user gets.

Everyone in the issues, the discussions, and the pull requests follows the [Code of Conduct](CODE_OF_CONDUCT.md).

By sending a pull request you agree to license your change under the [MIT License](LICENSE).
