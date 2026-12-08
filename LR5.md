# Лабораторная работа №5. WebGL, GitHub Pages и Docker

**Цель работы:** настроить сквозную сборку WebGL после успешных тестов, опубликовать игру в GitHub Pages и упаковать рабочие файлы в Docker-образ.

## Краткая теория

Сборка Unity WebGL состоит из HTML-страницы, JavaScript-загрузчика, кода WebAssembly и данных игры. Gzip уменьшает размер загрузки. Decompression Fallback встраивает JavaScript-распаковщик в загрузчик. Он нужен на статическом хостинге, если сервер не выставляет Content-Encoding для предсжатых файлов.

Артефакт Actions передаёт готовые файлы между задачами. Pages раздаёт игру по HTTPS. Docker упаковывает те же файлы вместе с Nginx, чтобы их можно было раздавать на другом сервере.

## Ход выполнения

Ветка LR5 создана от 9ba6686 ветки LR4. Использована Unity 6000.3.10f1 с WebGL Build Support. В EditorBuildSettings включена Assets/Scenes/SampleScene.unity. В параметрах WebGL заданы Gzip и Decompression Fallback.

Unity запускается в batchmode через BuildManager.BuildWebGL. Метод собирает отмеченные сцены, пишет результат в лог и завершает процесс кодом 0 или 1. Проверка читает ссылки из index.html, распаковывает .unityweb и сверяет сигнатуры WASM и UnityWebData. Размеры и SHA-256 сохранены отдельно.

Штатный workflow выполняет sanity_check, run_tests и build_game. После успешной компиляции build_docker_image и deploy_to_pages получают один WebGL-Build. Задача зеркалирования сохранена в исходном виде. Это позволяет проверять отдельно отказ тестов и этапы доставки.

Для публикации без облачного редактора используется отдельный workflow LR5. Он получает скомпилированные локально файлы из закреплённого коммита gh-pages. Источником Pages выбран GitHub Actions. Защищённое окружение принимает публикации только из main и LR5.

Nginx отдаёт gzip-файлы .unityweb с подходящим Content-Type. Smoke-тест сначала запускает образ и проверяет HTTP-заголовки. Затем локальный артефакт публикуется под отдельным тегом lr5-local, чтобы сохранить прежний latest.

## Проверка и результаты

Первая попытка остановилась при распаковке пакетов из-за ENOSPC на C:. Сборочная копия и временные файлы перенесены на D:. На следующей попытке финализация WebAssembly завершилась с 0xC0000409. В тот же момент Windows зафиксировала нехватку памяти. Кэш сохранён. При BINARYEN_CORES=1 и EMCC_CORES=1 Unity успешно собрала WebGL.

Проверка сигнатур показала, что значение 0 из методички в установленной Unity соответствует Brotli. Перед итоговой проверкой выбран Gzip (значение 1), резервная распаковка осталась включённой.

Локальная компиляция Unity завершена с кодом 0. В папке сборки найден index.html и действительный загрузчик. Проверены три gzip-потока: WebGL.data.unityweb — 8 223 172 байт, WebGL.framework.js.unityweb — 88 183 байт, WebGL.wasm.unityweb — 12 042 194 байт. Суммы SHA-256 сохранены в webgl-files.json.

В Chrome через локальный статический сервер без Content-Encoding все три ресурса получили HTTP 200. Игра загрузилась. JavaScript-исключений и ошибок распаковки не обнаружено.

Локальный Docker-контейнер отдал игру по HTTP. nginx -t завершился успешно. Для каждого .unityweb зафиксировано Content-Encoding: gzip. Chrome отрисовал игровую сцену.

GitHub Pages опубликован с источником GitHub Actions. Chrome открыл игру по HTTPS, загрузил все три .unityweb с HTTP 200 и выполнил ввод. Ошибок распаковки и JavaScript-исключений в журнале браузера не обнаружено. Пять файлов на HTTPS совпали с локальным артефактом по SHA-256.

Независимый прогон Actions №47964457417 использовал локальный результат. Статусы: Verify prebuilt WebGL (no Unity) — success, Smoke-test and publish isolated LR5 Docker tag — success, Deploy locally compiled artifact to GitHub Pages — success.

В GHCR подтверждён образ с настоящей игрой. Тег: ghcr.io/zatik-vustina/platformer-game:lr5-local-6a911f213c88d662cf37b8c92defc37cf19059c5. Digest: sha256:6249a12874a2009c5c147df0dd93a0fdb9c31e21f1f32b360d58cdb9efd96fb8. Сверка показала, что прежний latest сохранил свой digest.

Штатная облачная компиляция остаётся ограничена лицензированием Unity Personal. Ранее на GitHub Runner зафиксированы несовпадение привязки .ulf и отказ онлайн-активации 401. Повтор с прежними данными не запускался. GameCI документирует Personal, платную лицензию и сервер плавающих лицензий. Ручная офлайн-активация Personal Unity не поддерживается. Воспроизводимый путь при текущей лицензии — сборка в Unity Hub на рабочем компьютере с последующей публикацией артефакта. Для автоматической компиляции нужен поддерживаемый режим, например подходящая платная или плавающая лицензия, либо доверенный раннер с активированным редактором при соблюдении условий лицензии.

## Сетевые проверки на GitHub Pages

| Ресурс | HTTP | Размер, байт | SHA-256 |
| --- | ---: | ---: | --- |
| WebGL.data.unityweb | 200 | 8 223 172 | Совпадает |
| WebGL.framework.js.unityweb | 200 | 88 183 | Совпадает |
| WebGL.loader.js | 200 | 47 866 | Совпадает |
| WebGL.wasm.unityweb | 200 | 12 042 194 | Совпадает |
| index.html | 200 | 5 608 | Совпадает |

## Ключевой код

**Параметры WebGL**

```text
webGLCompressionFormat: 1
webGLDecompressionFallback: 1
```

**Локальная команда Unity CLI**

```text
Unity.exe -batchmode -nographics -projectPath "<проект>"
  -buildTarget WebGL -executeMethod BuildManager.BuildWebGL
  -quit -logFile unity-build.log
```

**Зависимости задач штатного workflow**

```text
build_game:
  needs: run_tests
build_docker_image:
  needs: build_game
deploy_to_pages:
  needs: build_game
```

## Ссылки

- [Игра на GitHub Pages](https://zatik-vustina.github.io/APRO_LR1_Zlata_Vustina/)
- [Коммит бинарного артефакта](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/tree/6a911f213c88d662cf37b8c92defc37cf19059c5)
- [Коммит настроек Unity](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/commit/57c9ba54ba19c53543ff88be7335b50a432e543f)
- [Прогон публикации](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/47964457417)
- [Доступные запуски Actions](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions)
- [Активация Unity в предыдущем прогоне](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/44640870788/attempts/2)
- [Пакет platformer-game](https://github.com/users/Zatik-Vustina/packages/container/package/platformer-game)
- [Режимы активации GameCI](https://game.ci/docs/github/activation/)

## Доказательства

![Publishing Settings в Unity с Gzip и Decompression Fallback](docs/screenshots/LR5/17-unity-web-settings.png)
*Publishing Settings в Unity с Gzip и Decompression Fallback*

![Журнал сборки и размеры выходных файлов в PowerShell](docs/screenshots/LR5/14-powershell-build.png)
*Журнал сборки и размеры выходных файлов в PowerShell*

![Файлы WebGL в Проводнике Windows](docs/screenshots/LR5/15-explorer-build.png)
*Файлы WebGL в Проводнике Windows*

![Заставка Unity на локальном статическом HTTP-сервере](docs/screenshots/LR5/01-local-start.png)
*Заставка Unity на локальном статическом HTTP-сервере*

![Игровая сцена на локальном HTTP-сервере](docs/screenshots/LR5/01-local-movement.png)
*Игровая сцена на локальном HTTP-сервере*

![Игровая сцена из локального Docker-контейнера](docs/screenshots/LR5/02-docker-movement.png)
*Игровая сцена из локального Docker-контейнера*

![Исходное положение персонажа в игре на GitHub Pages](docs/screenshots/LR5/03-pages-start.png)
*Исходное положение персонажа в игре на GitHub Pages*

![Персонаж после движения вправо на GitHub Pages](docs/screenshots/LR5/03-pages-movement.png)
*Персонаж после движения вправо на GitHub Pages*

![Граф зависимостей и итог независимого прогона GitHub Actions](docs/screenshots/LR5/05-cloud-overview.png)
*Граф зависимостей и итог независимого прогона GitHub Actions*

![Проверка и загрузка артефактов в GitHub Actions](docs/screenshots/LR5/06-cloud-verify.png)
*Проверка и загрузка артефактов в GitHub Actions*

![Успешная задача публикации игры на GitHub Pages](docs/screenshots/LR5/07-cloud-pages.png)
*Успешная задача публикации игры на GitHub Pages*

![Успешная проверка и публикация Docker-образа](docs/screenshots/LR5/08-cloud-docker.png)
*Успешная проверка и публикация Docker-образа*

![Файлы сборки в ветке gh-pages](docs/screenshots/LR5/09-pages-branch.png)
*Файлы сборки в ветке gh-pages*

![Пакет platformer-game с тегом LR5 в GitHub Packages](docs/screenshots/LR5/11-ghcr-package.png)
*Пакет platformer-game с тегом LR5 в GitHub Packages*

![Ветка LR5 на GitHub](docs/screenshots/LR5/10-lr5-branch.png)
*Ветка LR5 на GitHub*

## Вывод

Текущая игра собрана локальной Unity и работает по HTTPS на GitHub Pages. Штатная облачная компиляция реализована в YAML и ожидает рабочего лицензирования. Для сдачи нужно показать страницу с игрой и приложить ссылку на репозиторий в Google Classroom.

## Контрольные вопросы

1. **Почему Builds/WebGL исключена из Git и как файлы попадают в Docker и Pages?**
   Сборку можно воссоздать из исходников, а бинарные файлы увеличивают историю Git. В штатном CI задача build_game сохраняет WebGL-Build, а Docker и Pages скачивают его. При независимой доставке Actions берёт локальный артефакт из точного коммита gh-pages.

2. **Зачем build_game зависит от run_tests?**
   Сборка стартует после успешных тестов. При ошибке run_tests пропускаются build_game и обе зависимые задачи доставки.

3. **Что делает BuildManager.BuildWebGL?**
   Метод находит активные сцены, выбирает WebGL и вызывает BuildPipeline.BuildPlayer. Лог и код возврата сообщают пайплайну результат. Ненулевой код останавливает шаг.

4. **Почему нужен Decompression Fallback на Pages?**
   Если сервер не сообщает Content-Encoding: gzip для предсжатого файла, встроенный распаковщик Unity обработает его в браузере. Nginx в Docker позволяет указать заголовок явно, поэтому там работает нативная распаковка.

5. **Чем отличаются доставка через Pages и GHCR и зачем нужны теги?**
   Pages даёт адрес игры в браузере. Из GHCR скачивается образ, который нужно запустить. latest показывает текущую опубликованную версию, SHA фиксирует точную сборку и помогает откатиться. Резервный маршрут использует отдельный lr5-local.

6. **Почему сайт может вернуть 404 после успешной задачи?**
   Проверь включение Pages, источник публикации и index.html в корне. Для режима ветки нужны gh-pages и / (root). В используемом режиме Actions нужен успешный деплой артефакта. После публикации также возможна задержка обновления сайта.
