# Лабораторная работа №1. Автоматизация сборки 2D игры через командную строку (CLI)

[Главная страница](README.md)

**Цель** — подготовить игру Unity к WebGL-сборке, автоматизировать её запуск через PowerShell и оформить изменения в Git с проверкой через Pull Request.

## Краткая теория

Unity CLI принимает параметры проекта, платформы сборки, журнала и метода, который нужно выполнить. Режим `-batchmode` позволяет запустить автоматическую сборку без действий в редакторе. Скрипт в `Assets/Editor` может вызывать Editor API. Объект `BuildReport` сообщает результат, время, размер и ошибки сборки.

## Ход выполнения

1. Создала проект из шаблона 2D Platformer Microgame и открыла исходную сцену. Проверила, что `SampleScene` включена в общий список сцен Build Profiles. На рисунке 3 выделена платформа Windows. Цель WebGL задаёт `BuildManager.BuildWebGL` при вызове сборщика.

![Стартовое окно шаблона 2D Platformer](docs/screenshots/LR1/unity-template.png)

*Рисунок 1 — Стартовое окно шаблона 2D Platformer.*

![Игровая сцена в редакторе Unity](docs/screenshots/LR1/unity-scene.png)

*Рисунок 2 — Игровая сцена в редакторе Unity.*

![SampleScene в общем списке сцен Build Profiles, выделена Windows](docs/screenshots/LR1/build-profiles.png)

*Рисунок 3 — SampleScene в общем списке сцен Build Profiles. В момент захвата выбрана Windows.*

2. Добавила `Assets/Editor/BuildManager.cs`. Метод `BuildWebGL` получает включённые сцены из `EditorBuildSettings.scenes`. При пустом списке он завершает консольный процесс ошибкой. При наличии сцен метод вызывает `BuildPipeline.BuildPlayer` с платформой WebGL.

**Листинг 1 — фрагмент BuildManager.cs.**

```csharp
        // 1. Получаем список сцен, включенных в настройки проекта (Build Settings)
        string[] levels = GetScenes();

        if (levels.Length == 0)
        {
            Debug.LogError("[CI/CD] Ошибка: В Настройках Сборки (Build Settings) не найдено ни одной активной сцены!");
            ExitWithCode(1);
            return;
        }

        // 2. Конфигурируем параметры сборки
        BuildPlayerOptions buildPlayerOptions = new BuildPlayerOptions
        {
            scenes = levels,
            locationPathName = WebGLBuildPath,
            target = BuildTarget.WebGL,
            options = BuildOptions.None // Для отладочной сборки можно использовать BuildOptions.Development
        };

        // 3. Запускаем компиляцию
        BuildReport report = BuildPipeline.BuildPlayer(buildPlayerOptions);
        BuildSummary summary = report.summary;

        // 4. Анализируем результаты
        if (summary.result == BuildResult.Succeeded)
        {
            Debug.Log($"[CI/CD] УСПЕХ! WebGL билд успешно создан.");
            Debug.Log($"[CI/CD] Время сборки: {summary.totalTime.TotalSeconds:F2} сек. Размер: {summary.totalSize} байт.");
```

3. В настройках публикации WebGL выбрала `Compression Format → Disabled` для проверки через локальный статический сервер. Закрыла окно редактора и из корня проекта запустила сборку. На исходном снимке команды указана Unity 6000.3.10f1.

```powershell
$unity = Join-Path $env:ProgramFiles 'Unity\Hub\Editor\6000.3.10f1\Editor\Unity.exe'
& $unity -batchmode -nographics -executeMethod BuildManager.BuildWebGL -quit -logFile build_webgl.log
```

4. Проверила `build_webgl.log` и открыла результат через Live Server по HTTP. Unity создала `Builds/WebGL/index.html` и каталог `Build` с файлами игры. В браузере загрузилась сцена платформера.

![Сообщение об успешной WebGL-сборке в журнале Unity](docs/screenshots/LR1/unity-cli-result.png)

*Рисунок 4 — Сообщение об успешной WebGL-сборке в журнале Unity.*

![Игра в браузере по адресу 127.0.0.1:5500/index.html](docs/screenshots/LR1/live-server-game.jpg)

*Рисунок 5 — Локальная игра из ЛР №1. Кадрирован снимок браузера из исходного PDF-отчёта, с. 8.*

5. Добавила правила игнорирования генерируемых каталогов Git. Отправила изменения в `LR1`, открыла Pull Request и после проверки слила его в `main`.

![События одобрения и слияния в публичном PR №1](docs/screenshots/LR1/pull-request-review.png)

*Рисунок 6 — События одобрения и слияния в публичном PR №1.*

## Результаты и ссылки

- [Коммит скрипта сборки dc074fd](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/commit/dc074fd)
- [Исходный BuildManager.cs](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/dc074fd/Assets/Editor/BuildManager.cs)
- [PR №1 с проверкой и слиянием](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/pull/1) · [коммит слияния 05e4614](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/commit/05e4614)

## Вывод

Одна команда запускает воспроизводимую локальную WebGL-сборку. Журнал помогает понять, завершилась ли она успешно, а код возврата позволяет использовать тот же метод в автоматизации.

## Контрольные вопросы

1. **Зачем передавать `-nographics`?** Флаг отключает инициализацию графического устройства. Он помогает запускать фоновый редактор на сервере без графического сеанса.
2. **Что произойдёт без активных сцен?** `GetScenes()` вернёт пустой массив. Условие `levels.Length == 0` запишет ошибку, а `ExitWithCode(1)` завершит автоматическую сборку до вызова `BuildPipeline.BuildPlayer`.
3. **Почему BuildWebGL объявлен как `public static`?** Unity находит метод по имени `BuildManager.BuildWebGL` и вызывает его без экземпляра класса. Другие вспомогательные методы могут иметь закрытый доступ.
