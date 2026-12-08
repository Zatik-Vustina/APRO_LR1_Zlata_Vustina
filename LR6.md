# Лабораторная работа №6. Мониторинг пайплайна, Webhooks и Telegram-оповещения

[Главная страница](README.md)

**Цель** — отправлять результат CI в Telegram, передавать сведения об успешных и ошибочных задачах и подтвердить доставку сообщений.

## Краткая теория

Вместо постоянного опроса статуса пайплайн может сам отправить уведомление о завершении. Задача `notify` читает результаты предшественников из `needs`. Условие `always()` позволяет ей выполниться после ошибки или пропуска задачи. Telegram Bot API принимает HTTP POST с JSON на метод `sendMessage`.

## Ход выполнения

1. Настроила бота и цифровой идентификатор чата. `TELEGRAM_BOT_TOKEN` и `TELEGRAM_CHAT_ID` сохранены в GitHub Actions Secrets. Для ссылки в штатном сообщении предусмотрена переменная `UNITY_GAME_URL`. Игровой адрес доступен, а переменной в GitHub Actions Variables пока нет. [Игра на GitHub Pages](https://zatik-vustina.github.io/APRO_LR1_Zlata_Vustina/)
2. В ветке `LR6` добавила `notify`. Задача получает результаты `sanity_check`, `run_tests`, `mirror_repo` и `build_docker_image`. Штатное условие рассчитано на push в `main` основного репозитория. Для объединения с ЛР №5 задаче предстоит дождаться также `build_game` и `deploy_to_pages`.

**Листинг 1 — часть конфигурации notify.**

```yaml
notify:
  name: Notify in Telegram
  needs: [sanity_check, run_tests, mirror_repo, build_docker_image]
  if: ${{ always() && github.event_name == 'push' && github.ref == 'refs/heads/main' && github.repository == 'Zatik-Vustina/APRO_LR1_Zlata_Vustina' }}
  runs-on: ubuntu-latest
```

3. Python-скрипт собирает сообщение из контекста Actions и перечисляет ошибочные и пропущенные задачи. Он отправляет JSON в UTF-8 и требует от API одновременно HTTP 200 и `ok: true`.

**Листинг 2 — формирование полезной нагрузки.**

```python
payload = json.dumps({"chat_id": chat_id, "text": message}, ensure_ascii=False)
connection.request(
    "POST",
    f"/bot{token}/sendMessage",
    body=payload.encode("utf-8"),
    headers={"Content-Type": "application/json; charset=utf-8"},
)
```

4. Выполнила локальные и облачные проверки с HTTP-имитатором. Более поздняя серия включает десять тестов. Независимый workflow отдельно проверяет доставку Telegram без запуска редактора Unity.

![Независимая проверка с имитатором, реальная отправка пропущена](docs/screenshots/LR6/mock-only-run.png)

*Рисунок 1 — Независимая проверка с имитатором, реальная отправка пропущена.*

![Задача проверки логики успешна, ранняя реальная отправка завершилась ошибкой](docs/screenshots/LR6/earlier-delivery-failure.png)

*Рисунок 2 — Задача проверки логики успешна, ранняя реальная отправка завершилась ошибкой. Число проверок зафиксировано в журнале.*

5. После настройки числового ID успешно отправила два подписанных сообщения в прогоне №44653183039. Тексты в чате и журнал содержат один и тот же номер запуска. Первый сценарий моделирует успешный CI, второй — сбой `run_tests` и пропуск последующих задач.

![Успешный независимый прогон реальной отправки в Telegram](docs/screenshots/LR6/live-telegram-run.png)

*Рисунок 3 — Успешный независимый прогон реальной отправки в Telegram.*

![Полученное сообщение Telegram для смоделированного успешного сценария](docs/screenshots/LR6/telegram-success.jpg)

*Рисунок 4 — Полученное сообщение Telegram для смоделированного успешного сценария.*

![Полученное сообщение Telegram для смоделированного сбоя run_tests](docs/screenshots/LR6/telegram-failure.jpg)

*Рисунок 5 — Полученное сообщение Telegram для смоделированного сбоя run_tests.*

## Результаты и ссылки

| Проверка | Результат |
| --- | --- |
| HTTP-имитатор | 10 проверок в итоговом независимом запуске |
| Моделируемый успех | Telegram принял и доставил сообщение. HTTP 200, `ok=true` |
| Моделируемая ошибка `run_tests` | Telegram принял и доставил сообщение. HTTP 200, `ok=true` |
| Уведомления из полного пайплайна | Код штатной задачи в LR6. Отправка после реального успешного и реального аварийного CI ожидает проверки |
| Ссылка в штатном уведомлении | Pages доступен. Перед проверкой нужно настроить `UNITY_GAME_URL` |

- [Коммит реализации b9ce34c](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/commit/b9ce34c) · [итоговые изменения 28fc634](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/commit/28fc634)
- [Штатный workflow](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/28fc634/.github/workflows/main.yml) · [независимый workflow](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/28fc634/.github/workflows/lr6-notify-check.yml) · [исходный код отправки](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/28fc634/.github/scripts/telegram_notify.py)
- [Успешный независимый прогон](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/44653183039) · [задача реальной отправки](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/44653183039/job/136012922877)
- [Предыдущая неуспешная попытка отправки](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/44650496188)

## Вывод

Оба вида сообщения получили реальное подтверждение Telegram и видны в чате. Проверенный сценарий запущен отдельно от Unity. Для полного подтверждения осталось проверить отправку после успешного и аварийного прогона единого CI/CD.

## Контрольные вопросы

1. **Чем webhook отличается от polling?** Webhook отправляет запрос после события. При polling потребитель сам периодически запрашивает состояние. В CI уведомление инициирует завершившийся пайплайн.
2. **Почему токен и ID хранятся в Secrets?** Токен позволяет выполнять действия от имени бота, а ID указывает получателя. Secrets позволяют передать их в задачу без включения в код и историю.
3. **Для чего `needs` и `always()`?** `needs` задаёт зависимости и предоставляет их статусы. `always()` оставляет уведомление доступным после падения зависимой задачи. Без него уведомление об ошибке обычно пропустится.
4. **Как передаётся JSON в `sendMessage`?** Нужны поля `chat_id` и `text`. Curl отправляет POST с заголовком `Content-Type: application/json` и телом, например через `--data-binary @payload.json`. В проекте этот запрос формирует Python-скрипт.
