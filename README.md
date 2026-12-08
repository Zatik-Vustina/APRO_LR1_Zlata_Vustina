# Автоматизация разработки программного обеспечения

Автор — **Вустина Злата Дмитриевна**, группа **23-СТ**. Полоцкий государственный университет имени Евфросинии Полоцкой.

В основе проекта — **Unity 2D Platformer Microgame**. В игре можно двигаться по уровню, прыгать, собирать предметы и взаимодействовать с противниками. В лабораторных работах один проект использован для последовательной настройки сборки, проверок, доставки и уведомлений.

**Стек** — Unity 6000.3.10f1, C#, Git, GitHub Actions, Docker, Nginx, WebGL, GitHub Pages, Telegram Bot API.

## Лабораторные работы

| № | Отчёт | Подтверждённый результат |
| --- | --- | --- |
| 1 | [Автоматизация сборки 2D игры через командную строку (CLI)](LR1.md) | Локальная WebGL-сборка через Unity CLI. Pull Request с проверкой и слиянием |
| 2 | [Настройка репозиториев на GitHub и базовая автоматическая проверка проекта (Sanity Check)](LR2.md) | Sanity Check и резервное копирование истории подтверждены в GitHub Actions |
| 3 | [Контейнеризация веб-сервера в Docker и раздача сжатых файлов со стороны Nginx](LR3.md) | Игра с gzip работает в локальном контейнере. Облачный прогон опубликовал проверочный образ с заглушками |
| 4 | [Автоматизация тестирования (Unity Test Runner) в CI/CD](LR4.md) | Локально EditMode 1/1, PlayMode 2/2, вариант №3. Облачный запуск тестов блокирует активация Unity |
| 5 | [Автоматическая компиляция WebGL-игры в облаке и деплой на GitHub Pages](LR5.md) | Локально собранная игра опубликована на Pages и в GHCR. Облачная компиляция ожидает успешной активации Unity |
| 6 | [Мониторинг пайплайна, Webhooks и Telegram-оповещения](LR6.md) | Два сообщения доставлены в Telegram в независимом сценарии. Отправка после полного CI/CD ожидает двух проверочных прогонов |

Ветка `main` содержит реализацию ЛР №1–3. Тесты, новая цепочка сборки и уведомления находятся в ветках `LR4`–`LR6`. [PR с комплектом документации](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/pull/4)

## Запуск игры

**В браузере.** Откройте игру, дождитесь загрузки Unity, используйте ← и → для движения, пробел для прыжка. [Открыть игру на GitHub Pages](https://zatik-vustina.github.io/APRO_LR1_Zlata_Vustina/)

**В редакторе.** Клонируйте проект, добавьте его в Unity Hub и откройте его версией 6000.3.10f1. Откройте сцену `Assets/Scenes/SampleScene.unity` и нажмите Play. Для локальной WebGL-сборки установите в Hub модуль WebGL Build Support.

```powershell
git clone https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina.git
cd APRO_LR1_Zlata_Vustina
```

**В Docker.** Для игры используется тег с настоящей сборкой из ЛР №5. После запуска откройте `http://127.0.0.1:8080`.

```powershell
docker run --rm -p 127.0.0.1:8080:80 ghcr.io/zatik-vustina/platformer-game:lr5-local-6a911f213c88d662cf37b8c92defc37cf19059c5
```

## Результаты на GitHub

- [Исходная WebGL-автоматизация и проверка кода](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/pull/1)
- [Sanity Check и зеркалирование](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/38408658353) · [резервный репозиторий](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina_backup)
- [Упаковка Docker в ЛР №3](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/44634957265) · [образы GHCR](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/pkgs/container/platformer-game)
- [Unity Test Runner и диагностика CI](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/pull/3)
- [Публикация действующей игры](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/47964457417)
- [Независимая отправка двух уведомлений Telegram](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/44653183039)
