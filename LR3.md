# Лабораторная работа №3. Контейнеризация веб-сервера в Docker и раздача сжатых файлов со стороны Nginx

[Главная страница](README.md)

**Цель** — упаковать WebGL-сборку в Docker с Nginx, подтвердить корректную раздачу gzip и настроить публикацию проверочного образа в GHCR.

## Краткая теория

Docker-образ хранит сервер, настройки и файлы игры, а контейнер запускает этот образ. Для предварительно сжатого ресурса сервер отправляет его исходный тип в `Content-Type` и сообщает браузеру о сжатии через `Content-Encoding: gzip`. WASM после распаковки должен иметь тип `application/wasm`.

## Ход выполнения

1. Подготовила локальную Unity WebGL-сборку с Gzip. В этой работе распаковку выполняет браузер по HTTP-заголовку от Nginx. Docker копирует сборку из `Builds/WebGL` в каталог статических файлов.

**Листинг 1 — Dockerfile.**

```dockerfile
FROM nginx:alpine
RUN rm /etc/nginx/conf.d/default.conf
COPY nginx.conf /etc/nginx/conf.d/nginx.conf
RUN rm -rf /usr/share/nginx/html/*
COPY Builds/WebGL/ /usr/share/nginx/html/
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

2. Добавила отдельные правила для `.js.gz`, `.wasm.gz` и `.data.gz`. `try_files` возвращает 404, если конкретный сжатый ресурс отсутствует.

**Листинг 2 — nginx.conf.**

```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;
    location / { try_files $uri $uri/ /index.html; }
    location ~* \.js\.gz$ {
        types { }
        default_type application/javascript;
        add_header Content-Encoding gzip;
        try_files $uri =404;
    }
    location ~* \.wasm\.gz$ {
        types { }
        default_type application/wasm;
        add_header Content-Encoding gzip;
        try_files $uri =404;
    }
    location ~* \.data\.gz$ {
        types { }
        default_type application/octet-stream;
        add_header Content-Encoding gzip;
        try_files $uri =404;
    }
}
```

3. Собрала образ, затем запустила контейнер с доступом только через локальный порт 8080. Игра загружается в браузере, а `nginx -t` подтверждает синтаксис конфигурации.

```powershell
docker build -t apro-lr3-webgl:local .
docker run --name apro-lr3-webgl --rm -d -p 127.0.0.1:8080:80 apro-lr3-webgl:local
docker exec apro-lr3-webgl nginx -t
curl.exe -fsSI http://127.0.0.1:8080/Build/WebGL.wasm.gz
```

![Локальный контейнер apro-lr3-webgl во вкладке Files Docker Desktop](docs/screenshots/LR3/docker-desktop-container.jpg)

*Рисунок 1 — Локальный контейнер apro-lr3-webgl во вкладке Files Docker Desktop.*

![Терминал с docker ps, проверкой Nginx и HTTP 200 для сжатого WASM](docs/screenshots/LR3/docker-nginx-gzip.jpg)

*Рисунок 2 — Терминал с docker ps, проверкой Nginx и HTTP 200 для сжатого WASM.*

![WebGL-игра в браузере по локальному адресу](docs/screenshots/LR3/local-webgl.jpg)

*Рисунок 3 — WebGL-игра в браузере по локальному адресу.*

![Заголовки ответа WebAssembly во вкладке Network](docs/screenshots/LR3/devtools-network.png)

*Рисунок 4 — Заголовки ответа WebAssembly во вкладке Network.*

4. Добавила сборку образа после Sanity Check. На GitHub Runner создаются временные gzip-файлы для проверки упаковки и публикации. Для push в `main` GitHub Actions публикует образ под тегами `latest` и SHA коммита.

```yaml
build_docker_image:
  needs: sanity_check
  runs-on: ubuntu-latest
  permissions:
    contents: read
    packages: write
```

![Sanity Check, зеркало и публикация Docker-образа завершились успешно](docs/screenshots/LR3/actions-summary.png)

*Рисунок 5 — Sanity Check, зеркало и публикация Docker-образа завершились успешно.*

![Историческая версия образа, опубликованная в GHCR](docs/screenshots/LR3/ghcr-historical-version.png)

*Рисунок 6 — Историческая версия проверочного образа GHCR. На экране видны теги `latest` и SHA коммита.*

## Результаты и ссылки

- На сохранённом локальном запуске WASM вернул `HTTP 200`, `Content-Type: application/wasm` и `Content-Encoding: gzip`. На рисунках 1–4 показан контейнер с настоящей игрой.
- Облачный прогон подтвердил Sanity Check, зеркалирование и публикацию проверочного образа с временными файлами. При финальной сверке `latest` и SHA `ef039f3…` указывали на один манифест `sha256:95fd590144a4…`. В ЛР №5 образ с настоящей игрой получил отдельный тег.
- [Коммит ef039f3](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/commit/ef039f3) · [Dockerfile](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/ef039f3/Dockerfile) · [конфигурация Nginx](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/blob/ef039f3/nginx.conf)
- [Три задачи прогона ЛР №3](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina/actions/runs/44634957265) · [историческая версия GHCR](https://github.com/users/Zatik-Vustina/packages/container/platformer-game/1600761456)
- [Тот же коммит в резервном репозитории](https://github.com/Zatik-Vustina/APRO_LR1_Zlata_Vustina_backup/commit/ef039f3) · [игровой образ ЛР №5](LR5.md)

## Вывод

Локальный образ раздаёт рабочую игру с корректными MIME-типами и gzip. Облачная задача ЛР №3 проверяет упаковку и доставку образа по тому же Dockerfile.

## Контрольные вопросы

1. **Зачем `add_header Content-Encoding gzip`?** Он сообщает браузеру, что тело ответа надо распаковать перед обработкой. Сам заголовок не сжимает файл.
2. **Зачем временные файлы в пайплайне ЛР №3?** Локальная сборка исключена из истории Git и отсутствует на раннере. Временные ресурсы позволяют проверить Dockerfile и GHCR без запуска Unity. Из них нельзя запустить игру.
3. **Куда копируются WebGL-файлы?** В `/usr/share/nginx/html`, откуда Nginx раздаёт `index.html` и ресурсы.
4. **Зачем теги `latest` и SHA?** `latest` служит указателем на последнюю опубликованную версию этого маршрута, а тег SHA связывает образ с конкретным коммитом.
