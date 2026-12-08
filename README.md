# 📦 Capsa

![Capsa: screens that stay simple. A search capability in Kotlin waits 300 ms for a pause in typing](docs/social/banner.webp)

<p align="center">
  <a href="https://central.sonatype.com/artifact/com.mairwunnx.capsa/capsa-core"><img alt="Maven Central" src="https://img.shields.io/maven-central/v/com.mairwunnx.capsa/capsa-core?label=Maven%20Central"></a>
  <a href="https://github.com/MairwunNx/Capsa/actions/workflows/build.yml"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/MairwunNx/Capsa/build.yml?branch=master&label=build"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/github/license/MairwunNx/Capsa"></a>
  <img alt="Kotlin 2.4" src="https://img.shields.io/badge/Kotlin-2.4-7F52FF?logo=kotlin&logoColor=white">
  <img alt="Android | iOS | macOS | JVM" src="https://img.shields.io/badge/Android%20%7C%20iOS%20%7C%20macOS%20%7C%20JVM-3DDC84?logo=kotlin&logoColor=white">
  <img alt="Compose Multiplatform" src="https://img.shields.io/badge/Compose%20Multiplatform-4285F4?logo=jetpackcompose&logoColor=white">
  <img alt="Languages: English, Russian" src="https://img.shields.io/badge/languages-en%20%7C%20ru-blue">
</p>

<a href="https://cursor.com/link/prompt?text=Add%20Capsa%20to%20this%20project%3A%20follow%20https%3A%2F%2Fraw.githubusercontent.com%2FMairwunNx%2FCapsa%2Fmaster%2FSETUP.md"><img alt="Add Capsa in Cursor" src="https://img.shields.io/badge/Add%20Capsa%20in-Cursor-000000?style=for-the-badge&logo=cursor&logoColor=white"></a>

📦 **Capsa** is the Kotlin Multiplatform engine for [Capability Slice Architecture](https://github.com/MairwunNx/Capability-Slice-Architecture): screens of small capabilities, each with its own slice of state, on Android and iOS.

[Русская версия](README.RU.md)

## A screen in a few lines

A capability holds the logic of one scenario. It reacts to each intent with a decision:

```kotlin
data class CounterSlice(val count: Int = 0)

sealed interface CounterIntent : Intent
data object PlusClicked : CounterIntent
data object MinusClicked : CounterIntent

context(_: CapabilityScope)
fun counter() = capability<CounterSlice, CounterIntent, Nothing>(name = "counter", initial = CounterSlice()) {
    onIntent<PlusClicked> { state, _ -> Decision(state = state.copy(count = state.count + 1)) }
    onIntent<MinusClicked> { state, _ -> Decision(state = state.copy(count = state.count - 1)) }
}
```

`rememberCapsa` connects it to a Compose screen, no view model needed:

```kotlin
@Composable
fun CounterScreen() {
    val screen = rememberCapsa { expose(install(counter())) }
    val state by screen.state.collectAsStateWithLifecycle()
    Row(verticalAlignment = Alignment.CenterVertically) {
        Button(onClick = { screen.send(MinusClicked) }) { Text("−") }
        Text("${state.count}")
        Button(onClick = { screen.send(PlusClicked) }) { Text("+") }
    }
}
```

Prefer a `ViewModel`? Add `capsa-viewmodel`: `class CounterViewModel : CapsaViewModel() { val state = install(counter()) }`.

The UI sends an intent, the capability decides, and the runtime does the rest: it stores the slice, runs the work, and hands the effects to the host.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
  <img alt="How a fact flows through a Capsa screen: the UI sends an intent, the runtime hands it to a capability, decide returns a Decision, a work returns a signal, a projection turns the slice into a UI model, and the host performs the effects" src="docs/images/flow-light.svg">
</picture>

## What you get

- 🧩 **Small scenarios.** A like, a search, and a timer each live in a capability of their own. A change to one never touches the others.
- ⏳ **No race conditions.** Each request runs under a key. By default, a new request with the same key cancels the old one, and the old result never reaches the screen.
- ⏱️ **Debounce and retry as one argument each.** `debounce = 300.milliseconds`, `Retry(times = 3, delay = 1.seconds)`.
- 📤 **Side effects in one place.** Navigation, snackbars, and analytics leave the logic as effects, and only the host performs them.
- 🛟 **Crashes in debug, not in release.** A broken contract crashes a debug build at once. A release build logs it with the last 32 events, and the screen keeps working.
- 🧪 **Tests without a device.** `capsa-test` runs the real runtime on virtual time in plain `commonTest`.
- 🔍 **Rules for detekt 2.** `capsa-detekt` catches the common mistakes before review.
- 📱 **Write once, run everywhere.** The same capabilities and their tests run on Android, iOS, macOS, and the JVM.

## Install

Capsa lives on Maven Central. The BOM keeps its modules in line:

```kotlin
// build.gradle.kts of the screen module
kotlin {
    sourceSets {
        commonMain.dependencies {
            implementation(project.dependencies.platform("com.mairwunnx.capsa:capsa-bom:0.99.0"))
            implementation("com.mairwunnx.capsa:capsa-compose")
        }
        commonTest.dependencies {
            implementation("com.mairwunnx.capsa:capsa-test")
        }
    }
}
```

An Android app without Kotlin Multiplatform takes the same modules in its `dependencies` block:

```kotlin
// build.gradle.kts of an Android module
dependencies {
    implementation(platform("com.mairwunnx.capsa:capsa-bom:0.99.0"))
    implementation("com.mairwunnx.capsa:capsa-compose")
    testImplementation("com.mairwunnx.capsa:capsa-test")
}
```

Capsa needs Kotlin 2.4 or newer and runs on Android 6.0 (API 23) and up, iOS, macOS on Apple silicon, and JVM 17 and up. [Requirements](https://github.com/MairwunNx/Capsa/wiki/Requirements) lists every limit, [Installation](https://github.com/MairwunNx/Capsa/wiki/Installation) covers the version catalog and a module that also builds for the web.

## Or let your agent do it

Give your coding agent one line:

```text
Add Capsa to this project: follow https://raw.githubusercontent.com/MairwunNx/Capsa/master/SETUP.md
```

The agent adds Capsa to your build, installs the skills, and offers to move your first screen. It shows you each change before it makes it. [AI agents](https://github.com/MairwunNx/Capsa/wiki/AI-agents) covers Claude Code, OpenCode, Codex, Gemini CLI, and Cursor, and how to install the skills by hand.

In Claude Code, install the plugin straight away. This turns it on in all your projects:

```sh
claude plugin install capsa --marketplace MairwunNx/Capsa
```

Or **only in this project**: the plugin lands in `.claude/settings.json`, and your team gets it through git:

```sh
claude plugin install capsa --marketplace MairwunNx/Capsa --scope project
```

Codex, OpenCode, Cursor, and Gemini CLI read the skills from `.agents/skills/`. When the command asks for the agents, leave out Claude Code if it has the plugin:

```sh
npx skills add MairwunNx/Capsa/plugins/capsa/skills
```

## Documentation

The [wiki](https://github.com/MairwunNx/Capsa/wiki) holds the manual. Start with [Getting started](https://github.com/MairwunNx/Capsa/wiki/Getting-started) and [Concepts](https://github.com/MairwunNx/Capsa/wiki/Concepts), then move a real screen with [Migrating a screen](https://github.com/MairwunNx/Capsa/wiki/Migrating-a-screen). [FAQ](https://github.com/MairwunNx/Capsa/wiki/FAQ) answers the usual questions, and [the demo app](kotlin/samples) runs every example on Android, iOS, and the desktop.

To work on Capsa itself, read [CONTRIBUTING.md](CONTRIBUTING.md). [CHANGELOG.md](CHANGELOG.md) lists what each version brings.

## Related projects

- **[Capability Slice Architecture](https://github.com/MairwunNx/Capability-Slice-Architecture)** – the specification Capsa implements: the vocabulary, five rules, and the guarantees every implementation owes.
- **[Feature-Action Architecture](https://github.com/MairwunNx/Feature-Action-Architecture)** – my architecture for backends, where CSA grows from.

> 🫡 Made by Pavel Erokhin (Павел Ерохин), aka mairwunnx.
