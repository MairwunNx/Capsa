# 📦 Capsa

![Capsa: экраны, которые остаются простыми. Capability поиска на Kotlin ждёт паузы в наборе 300 мс](docs/social/banner.webp)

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

📦 **Capsa** — движок Kotlin Multiplatform для [Capability Slice Architecture](https://github.com/MairwunNx/Capability-Slice-Architecture): экраны из маленьких capability, у каждой свой slice состояния, на Android и iOS.

[English version](README.md)

## Экран в несколько строк

Capability держит логику одного сценария и на каждый интент реагирует решением:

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

`rememberCapsa` подключает её к Compose-экрану без view model:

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

Привыкли к `ViewModel`? Добавьте `capsa-viewmodel`: `class CounterViewModel : CapsaViewModel() { val state = install(counter()) }`.

UI отправляет интент, capability решает, а остальное делает runtime: сохраняет slice, запускает работу и передаёт эффекты хосту.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
  <img alt="Как факт проходит через экран Capsa: UI отправляет интент, runtime передаёт его capability, decide возвращает Decision, работа возвращает сигнал, проекция превращает slice в UI-модель, а хост выполняет эффекты" src="docs/images/flow-light.svg">
</picture>

## Что вы получаете

- 🧩 **Маленькие сценарии.** Лайк, поиск и таймер живут каждый в своей capability. Правка одного не задевает остальные.
- ⏳ **Без гонок запросов.** Каждый запрос идёт под своим ключом. По умолчанию новый запрос с тем же ключом отменяет прежний, и результат прежнего не попадёт на экран.
- ⏱️ **Debounce и retry — по одному аргументу.** `debounce = 300.milliseconds`, `Retry(times = 3, delay = 1.seconds)`.
- 📤 **Побочные эффекты в одном месте.** Навигация, снекбары и аналитика выходят из логики эффектами, и выполняет их только хост.
- 🛟 **Падает в debug, не в release.** Нарушенный контракт сразу роняет debug-сборку. Release-сборка пишет его в лог с последними 32 событиями, и экран работает дальше.
- 🧪 **Тесты без устройства.** `capsa-test` запускает настоящий runtime на виртуальном времени в обычном `commonTest`.
- 🔍 **Правила для detekt 2.** `capsa-detekt` ловит частые ошибки до ревью.
- 📱 **Write once, run everywhere.** Одни и те же capability и их тесты работают на Android, iOS, macOS и JVM.

## Установка

Capsa лежит в Maven Central. BOM выравнивает версии её модулей:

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

Android-приложение без Kotlin Multiplatform берёт те же модули в блоке `dependencies`:

```kotlin
// build.gradle.kts of an Android module
dependencies {
    implementation(platform("com.mairwunnx.capsa:capsa-bom:0.99.0"))
    implementation("com.mairwunnx.capsa:capsa-compose")
    testImplementation("com.mairwunnx.capsa:capsa-test")
}
```

Capsa нужен Kotlin 2.4 или новее, а работает она на Android 6.0 (API 23) и новее, iOS, macOS на Apple silicon и JVM 17 и новее. Все ограничения перечислены на странице [Requirements](https://github.com/MairwunNx/Capsa/wiki/Requirements), а [Installation](https://github.com/MairwunNx/Capsa/wiki/Installation) рассказывает о version catalog и о модуле, который собирается ещё и для веба.

## Или поручите это агенту

Дайте своему агенту одну строку:

```text
Add Capsa to this project: follow https://raw.githubusercontent.com/MairwunNx/Capsa/master/SETUP.md
```

Агент подключит Capsa к сборке, поставит скиллы и предложит перевести первый экран. Каждую правку он сначала покажет вам. Страница [AI agents](https://github.com/MairwunNx/Capsa/wiki/AI-agents) описывает Claude Code, OpenCode, Codex, Gemini CLI и Cursor и то, как поставить скиллы вручную.

В Claude Code плагин ставится сразу, и он включится во всех ваших проектах:

```sh
claude plugin install capsa --marketplace MairwunNx/Capsa
```

Или **только в этом проекте**: плагин попадёт в `.claude/settings.json`, и команда получит его через git:

```sh
claude plugin install capsa --marketplace MairwunNx/Capsa --scope project
```

Codex, OpenCode, Cursor и Gemini CLI читают скиллы из `.agents/skills/`. Когда команда спросит про агентов, не выбирайте Claude Code, если у него уже есть плагин:

```sh
npx skills add MairwunNx/Capsa/plugins/capsa/skills
```

## Документация

Руководство живёт в [вики](https://github.com/MairwunNx/Capsa/wiki), на английском. Начните с [Getting started](https://github.com/MairwunNx/Capsa/wiki/Getting-started) и [Concepts](https://github.com/MairwunNx/Capsa/wiki/Concepts), а потом переведите настоящий экран по странице [Migrating a screen](https://github.com/MairwunNx/Capsa/wiki/Migrating-a-screen). [FAQ](https://github.com/MairwunNx/Capsa/wiki/FAQ) отвечает на частые вопросы, а [демо-приложение](kotlin/samples) запускает каждый пример на Android, iOS и десктопе.

Чтобы работать над самой Capsa, прочитайте [CONTRIBUTING.md](CONTRIBUTING.md). [CHANGELOG.md](CHANGELOG.md) описывает, что приносит каждая версия.

## Связанные проекты

- **[Capability Slice Architecture](https://github.com/MairwunNx/Capability-Slice-Architecture)** — спецификация, которую реализует Capsa: словарь, пять правил и гарантии, которые обязана дать каждая реализация.
- **[Feature-Action Architecture](https://github.com/MairwunNx/Feature-Action-Architecture)** — моя архитектура для бэкендов, из которой выросла CSA.

> 🫡 Made by Pavel Erokhin (Павел Ерохин), aka mairwunnx.
