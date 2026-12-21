# OpryGram Server (+ OWNER & ADMIN Web Panel)

Самостоятельный MTProto-сервер **OpryGram** (на базе [owpengram/owpengram-server](https://github.com/owpengram/owpengram-server), Layer 225–233, Apache-2.0) с готовым **Docker-образом**, **встроенным веб-клиентом** и **веб-панелью OWNER & ADMIN**.

Полностью совместим с [OpryGram Android (`OpryGram.apk`)](https://github.com/aliyevaliyev121212-bot/oprygram-android).

## Что уже есть из коробки
- **MTProto-сервер + WebSocket + встроенный веб-клиент** на порту `2398`
- **Веб-панель OWNER & ADMIN** на порту `2600`:
  - владелец (`*`) и отдельные аккаунты администраторов с правами по разделам;
  - бан / заморозка пользователей;
  - выдача **OpryGram Stars**, **Premium** и настройка тарифов;
  - подарки, коллекционные улучшения и выдача подарков;
  - выпуск **NFT-юзернеймов** и анонимных номеров (`+888`);
  - официальные галочки верификации и метки ботов;
  - массовые рассылки и журнал аудита;
  - статистика аккаунтов, сообщений, CPU/RAM/диска и хранилища.
- Готовый multi-arch образ (`amd64` + `arm64`):  
  `ghcr.io/aliyevaliyev121212-bot/oprygram-server:latest`

Подробная инструкция по ролям и правам: [docs/OWNER_ADMIN_GUIDE.md](docs/OWNER_ADMIN_GUIDE.md).

## Бесплатный запуск за 1 команду (Oracle Cloud Always Free / любой Ubuntu VPS)
> Почему нужен VM/VPS с открытым TCP-портом: бесплатные PaaS вроде Render Free дают только HTTP/HTTPS, а Android-клиент `OpryGram.apk` подключается по протоколу MTProto (TCP `:2398`). На **Oracle Cloud Always Free** (0 ₽, ARM 4 vCPU / 24 GB RAM) всё работает полностью бесплатно и без ограничений.

```bash
curl -fsSL https://raw.githubusercontent.com/aliyevaliyev121212-bot/oprygram-server/main/deploy/oracle-free-install.sh | bash
```

После запуска:
- **Подключить в `OpryGram.apk`:** Добавить сервер → `<IP>:2398`
- **Веб-клиент:** `http://<IP>:2398/`
- **OWNER & ADMIN панель:** `http://<IP>:2600/`

## Альтернатива 100% без карты (только Render Free + Neon)
Если вам не нужен MTProto-порт прямо сейчас и устраивает веб/REST-вариант без карты — используйте готовый `render.yaml` из вашего репозитория `oprygram-app` (он уже содержит Ktor-сервер + OWNER/ADMIN панели + Neon PostgreSQL).

## Ручной запуск через Docker Compose
```bash
git clone https://github.com/aliyevaliyev121212-bot/oprygram-server.git
cd oprygram-server
cp .env.example .env
# Заполните секреты в .env (POSTGRES_PASSWORD, OWNER_PASSWORD, ADMIN_API_TOKEN, PUBLIC_HOST)
docker compose up -d
```

## Лицензия
Apache License 2.0 — см. `LICENSE` (на базе `owpengram/owpengram-server`).
