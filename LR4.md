# Лабораторная работа №4. Автоматизация тестирования (Unity Test Runner) в CI/CD

[Главная страница](README.md)

**Цель** — настроить EditMode и PlayMode в Unity и поставить их перед контейнеризацией. По индивидуальному варианту №3 нужно проверить, что `Health.Die()` обнуляет HP и переводит `IsAlive` в `false`.

## Краткая теория

EditMode подходит для проверки структуры сцены и кода редактора. PlayMode запускает игровой цикл и подходит для компонентов, которые зависят от поведения Unity во время игры. `.asmdef` задаёт отдельную сборку и её зависимости. CI связывает тесты с последующими задачами через `needs`.

## Ход выполнения

1. Выделила игровой код в `GameAssembly` и подключила его к сборкам `Tests` и `PlayModeTests`. EditMode-сборка ограничена платформой Editor и пользуется `UnityEditor.SceneManagement`.
2. В EditMode открыла `SampleScene` как сцену предварительного просмотра. Тест проверяет один объект `Player`, тег `Player`, компоненты `PlayerController` и `Health`. В `finally` сцена закрывается.
3. В PlayMode создала тестовый объект с `Health` и тремя HP. Базовый тест вызывает `Decrement()` и проверяет, что игрок переживает первые два удара и погибает от третьего. Дополнительный тест проверяет `Die()`. Закрытое поле `currentHP` читается через рефлексию в тесте.

**Листинг 1 — тест варианта №3 из PlayerHealthTests.cs.**

```csharp
    [UnityTest]
    public IEnumerator PlayMode_Variant3_Die_SetsHealthToZero()
    {
        var currentHP = typeof(Health).GetField("currentHP", BindingFlags.Instance | BindingFlags.NonPublic);
        Assert.That(currentHP, Is.Not.Null, "Health must expose its current HP to this test via reflection.");
        Assert.That(currentHP.GetValue(health), Is.EqualTo(3));
        Assert.That(health.IsAlive, Is.True);

        health.Die();

        Assert.That(currentHP.GetValue(health), Is.EqualTo(0));
        Assert.That(health.IsAlive, Is.False);
        yield break;
    }
```

4. Выполнила тесты через `Window → General → Test Runner`. На новых локальных снимках видны зелёные статусы и количество тестов в обеих вкладках.

![Локальный Unity Test Runner. EditMode 1/1, EditMode_PlayerTag_IsCorrect](docs/screenshots/LR4/unity-test-runner-editmode.jpg)

*Рисунок 1 — Локальный Unity Test Runner. EditMode 1/1, EditMode_PlayerTag_IsCorrect.*

![Локальный Unity Test Runner. PlayMode 2/2 с тестом варианта №3](docs/screenshots/LR4/unity-test-runner-playmode.jpg)

*Рисунок 2 — Локальный Unity Test Runner. PlayMode 2/2 с тестом варианта №3.*

5. Проверила отрицательный сценарий локально. Временная проверка с намеренным отказом дала `Failed`. После восстановления EditMode снова прошёл. В облачном workflow Docker и зеркало объявлены зависимыми от `run_tests`.

**Таблица 1 — сводка из четырёх локальных XML-отчётов Unity Test Framework.**

| Прогон | Пройдено | Ошибок |
| --- | ---: | ---: |
| EditMode | 1/1 | 0 |
| PlayMode | 2/2 | 0 |
| Намеренно проваленный EditMode | 0/1 | 1 |
| EditMode после восстановления | 1/1 | 0 |

**Схема 1 — последовательность задач.**

```text
sanity_check → run_tests → build_docker_image
                         → mirror_repo
```

6. Проверила облачные попытки. Первый диагностический артефакт был сохранён до запуска Unity. При повторной активации Unity Personal зафиксированы ошибка 400 привязки машины и ответ 401 онлайн-активации. В артефакте повторной попытки сохранился `gameci.log`, а XML результатов тестов отсутствует. Docker пропущен после ошибки активации. Сценарий падения самого теста пока подтверждён только локально.

![Артефакт test-results из облачной попытки до запуска тестов](docs/screenshots/LR4/test-results-artifact.png)

*Рисунок 3 — Артефакт test-results из облачной попытки до запуска тестов.*

![Ошибка активации Unity на GitHub Runner и пропущенные зависимые задачи](docs/screenshots/LR4/actions-unity-activation-failure.png)

*Рисунок 4 — Ошибка активации Unity на GitHub Runner и пропущенные зависимые задачи.*

## Результаты и ссылки

| Сценарий | Результат |
| --- | --- |
| EditMode в локальном редакторе | 1/1 |
| PlayMode в локальном редакторе | 2/2, включая вариант №3 |
| Намеренный сбой и восстановление | Локально 0/1, после восстановления 1/1. Облачный отрицательный тест ожидает активации |
| Облачный запуск | Ошибка активации Unity, тесты и зависимые задачи не завершены |

- [Коммит тестов 6946dde](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/commit/6946dde) · [вариант №3 в исходном коде](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/6946dde/Assets/Tests/PlayMode/PlayerHealthTests.cs)
- [Облачный workflow ветки LR4](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/3b0e85b/.github/workflows/main.yml) · [открытый PR №3](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/pull/3)
- [Прогон с диагностическим артефактом](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/44637797043) · [попытка активации Unity](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/44640870788/attempts/2)

## Вывод

Локальные тесты подтверждают структуру сцены, обработку урона и механику `Die()` по варианту №3. В CI настроен шлюз качества. Для подтверждения тестов на раннере требуется пройти этап лицензирования.

## Контрольные вопросы

1. **Чем различаются EditMode и PlayMode?** EditMode проверяет код и структуру в контексте редактора. PlayMode выполняет проверки в игровом режиме с жизненным циклом компонентов.
2. **Для чего нужен `.asmdef`?** Он отделяет тестовый код от игрового и позволяет явно задать зависимости, включая ссылку на `GameAssembly`.
3. **Почему Docker зависит от `run_tests`?** Если тесты или их запуск завершатся ошибкой, GitHub Actions пропустит контейнеризацию. Так неисправная сборка не дойдёт до упаковки.
4. **Как влияет `includePlatforms`?** Ограничение `Editor` подходит для редакторской тестовой сборки и исключает её из обычного плеера. PlayMode-сборка не получает это ограничение в проекте. Режим тестов задаётся тестовой сборкой и выбранным запуском.
