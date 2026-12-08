# Лабораторная работа №5. Автоматическая компиляция WebGL-игры в облаке и деплой на GitHub Pages

[Главная страница](README.md)

**Цель** — настроить WebGL-сборку после успешных тестов и доставить игровую версию в GitHub Pages и GHCR.

## Краткая теория

WebGL Player включает HTML, JavaScript-загрузчик, WebAssembly и данные игры. Unity Gzip уменьшает объём передачи. С параметром Decompression Fallback загрузчик может распаковать `.unityweb` на стороне клиента, если сервер не выставляет `Content-Encoding: gzip`. В контейнере Nginx можно настроить эти заголовки. Артефакт GitHub Actions переносит файлы между изолированными задачами.

## Ход выполнения

1. Создала `LR5` от состояния ЛР №4. В Unity 6000.3.10f1 включила сцену `Assets/Scenes/SampleScene.unity`, выбрала Gzip и Decompression Fallback. В `ProjectSettings.asset` закреплены значения `webGLCompressionFormat: 1` и `webGLDecompressionFallback: 1`.

![Параметры Gzip и Decompression Fallback в Unity](docs/screenshots/LR5/17-unity-web-settings.png)

*Рисунок 1 — Параметры Gzip и Decompression Fallback в Unity.*

2. Собрала игру локальным вызовом `BuildManager.BuildWebGL`. Первый запуск остановился с `ENOSPC` при распаковке пакетов. После переноса сборочной копии и временных файлов на другой диск Binaryen вернул `0xC0000409` на финализации WASM, и Windows сообщила о нехватке памяти. Удалось сохранить кэш, ограничить параллелизм Emscripten и Binaryen и завершить сборку с кодом 0.

```powershell
$env:BINARYEN_CORES = '1'
$env:EMCC_CORES = '1'
$unity = Join-Path $env:ProgramFiles 'Unity\Hub\Editor\6000.3.10f1\Editor\Unity.exe'
& $unity -batchmode -nographics -projectPath (Get-Location).Path `
  -buildTarget WebGL -executeMethod BuildManager.BuildWebGL `
  -quit -logFile unity-build.log
```

![Журнал Unity и параметры сборки в PowerShell](docs/screenshots/LR5/14-powershell-build.png)

*Рисунок 2 — Журнал Unity и параметры сборки в PowerShell.*

![Игровые файлы WebGL в Проводнике](docs/screenshots/LR5/15-explorer-build.png)

*Рисунок 3 — Игровые файлы WebGL в Проводнике.*

3. Реализовала штатную цепочку GitHub Actions. Unity builder вызывает метод сборки, валидация проверяет игровые файлы, а `WebGL-Build` передаётся задачам Docker и Pages.

**Листинг 1 — зависимости доставки.**

```yaml
build_game:
  needs: run_tests
build_docker_image:
  needs: build_game
deploy_to_pages:
  needs: build_game
```

4. При блокировке Unity Personal использовала независимый workflow `lr5-local-webgl.yml`. Он читает закреплённый коммит артефакта `6a911f2` из `gh-pages`, проверяет формат и сигнатуры файлов, загружает их как артефакт и передаёт на GitHub Pages. В том же прогоне контейнер проходит быструю проверку HTTP перед публикацией в GHCR под отдельным игровым тегом.

![Граф задач независимого прогона публикации](docs/screenshots/LR5/05-cloud-overview.png)

*Рисунок 4 — Граф задач независимого прогона публикации.*

![Успешная доставка локально собранного WebGL в GitHub Pages](docs/screenshots/LR5/07-cloud-pages.png)

*Рисунок 5 — Успешная доставка локально собранного WebGL в GitHub Pages.*

![Успешная проверка и доставка игрового Docker-образа](docs/screenshots/LR5/08-cloud-docker.png)

*Рисунок 6 — Успешная проверка и доставка игрового Docker-образа.*

![Пакет platformer-game с отдельным тегом ЛР №5](docs/screenshots/LR5/11-ghcr-package.png)

*Рисунок 7 — Пакет platformer-game с отдельным тегом ЛР №5.*

5. Открыла GitHub Pages по HTTPS и проверила загрузку и управление. Пять опубликованных файлов совпали с локальной сборкой по SHA-256. Браузерный прогон зафиксировал движение персонажа.

![Игровая сцена на GitHub Pages до ввода](docs/screenshots/LR5/03-pages-start.png)

*Рисунок 8 — Игровая сцена на GitHub Pages до ввода.*

![Игровая сцена на GitHub Pages после движения вправо](docs/screenshots/LR5/03-pages-movement.png)

*Рисунок 9 — Игровая сцена на GitHub Pages после движения вправо.*

## Результаты и ссылки

| Проверка | Результат |
| --- | --- |
| Локальная компиляция Unity | Код выхода 0, игровые данные и WASM |
| Доставка на Pages | HTTP 200 по HTTPS для `index.html` и четырёх файлов из `Build/`. При финальной проверке 5 из 5 совпали по SHA-256 с локальной сборкой |
| Docker с реальной игрой | Подтверждён отдельный тег `lr5-local-6a911f2…`, манифест `sha256:6249a12874a2…` |
| Полная облачная компиляция | Workflow реализован в LR5. Прогон №47964457417 публикует сборку, выполненную локально. Облачная компиляция ожидает рабочей активации |

- [Работающая игра на GitHub Pages](https://zatik-vustina.github.io/APRO_LR1_Zlata_Vustina/)
- [Коммит настройки Gzip 57c9ba5](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/commit/57c9ba5) · [точная версия локального артефакта](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/tree/6a911f213c88d662cf37b8c92defc37cf19059c5)
- [Штатный workflow](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/73564ae/.github/workflows/main.yml) · [workflow доставки локальной сборки](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/73564ae/.github/workflows/lr5-local-webgl.yml)
- [Успешный прогон доставки](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/47964457417) · [образ с тегом ЛР №5](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/pkgs/container/platformer-game)

## Вывод

Одна проверенная локальная сборка доставлена на GitHub Pages и в GHCR. Сайт обслуживает игровые ресурсы по HTTPS, а из контейнера можно запустить ту же игру. Для полного облачного цикла требуется рабочая активация Unity на раннере.

## Контрольные вопросы

1. **Почему `Builds/WebGL` исключена из Git и как передаются файлы?** Это генерируемые бинарные данные. В штатной схеме `build_game` загружает артефакт `WebGL-Build`, а две задачи доставки скачивают его. Независимый workflow получает точный коммит предварительно собранного артефакта.
2. **Зачем `needs: run_tests`?** Сборка стартует после успешной проверки. Если тесты падают, зависимые задачи компиляции, Docker и Pages пропускаются.
3. **Что делает `BuildManager.BuildWebGL`?** Выбирает включённые сцены, настраивает WebGL и вызывает `BuildPipeline.BuildPlayer`. Журнал и код завершения сообщают результат GitHub Actions.
4. **Зачем Decompression Fallback при публикации на Pages?** Unity использует встроенный распаковщик, когда сервер не объявляет gzip для ресурса. Nginx можно настроить на явный `Content-Encoding`, и тогда распаковку выполняет браузер по HTTP-заголовку.
5. **Чем Pages отличается от GHCR?** Pages раздаёт игру по HTTPS, а GHCR хранит образ, который запускается через Docker. `latest` указывает на последнюю версию штатного маршрута, тег SHA помогает выбрать конкретную сборку. Для локального артефакта использован отдельный тег.
6. **Почему даже после успешного деплоя возможен 404?** Надо проверить источник в настройках Pages, наличие `index.html` в корне публикуемого каталога и URL. В режиме публикации из ветки проверяют также саму ветку и папку. Сайт может обновиться с задержкой.
