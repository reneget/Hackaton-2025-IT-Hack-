# Hackaton-2025-IT-Hack-

Учебный прототип системы доступа на смарт-картах для хакатона «ГОРОД IT:
HACK 2025». Карта хранит секрет и идентификатор владельца, ридер передаёт
серверу `id`, случайную энтропию и вычисленный ключ, а сервер повторно
генерирует ключ по секрету из базы и проверяет совпадение.

## Идея

- На карте лежат `id` владельца, срок жизни и «секрет» — часть входных данных
  криптографического алгоритма.
- При контакте со считывателем карта генерирует случайный набор байтов
  (энтропию) и пароль по алгоритму `HMAC-SHA512(secret, entropy)`.
- Ридер отправляет на сервер `id`, энтропию и пароль.
- Сервер достаёт секрет пользователя из БД, повторяет вычисление и сравнивает
  ключи. При совпадении доступ разрешается.

Секрет карты при этом не передаётся ни считывателю, ни по сети.

## Архитектура

```text
┌────────────┐   id, entropy, key   ┌────────────┐   API   ┌────────────┐
│  Карта /   │ ───────────────────► │    Ридер   │ ──────► │  Сервер    │
│  эмулятор  │                      │ (эмулятор) │         │ (FastAPI)  │
└────────────┘                      └────────────┘         └─────┬──────┘
                                                                │ HTTP
                                                          ┌─────▼──────┐
                                                          │    БД      │
                                                          │ PostgreSQL │
                                                          └────────────┘
```

Компоненты репозитория:

| Путь | Назначение |
|---|---|
| `crypto/` | генерация энтропии и ключа: `HMAC-SHA512(secret, entropy)` |
| `database/` | FastAPI-сервис пользователей и ключей поверх PostgreSQL/SQLAlchemy |
| `main_server/` | FastAPI-сервер проверки пароля и веб-админ-панель |
| `emulator/` | эмуляторы карты (`card.py`) и ридера (`reader.py`) |
| `docker-compose.yml` | PostgreSQL, Loki, Grafana, `database`, `main_server` |

Логи всех сервисов уходят в Loki и доступны в Grafana.

## Быстрый старт

```bash
git clone https://github.com/reneget/Hackaton-2025-IT-Hack-.git
cd Hackaton-2025-IT-Hack-
docker compose up -d --build
```

После сборки:

| Сервис | Адрес |
|---|---|
| API базы данных | http://localhost:8000 |
| Сервер проверки и админ-панель | http://localhost:8001/server/admin/login |
| PostgreSQL | `localhost:5433` |
| Loki | http://localhost:3100 |
| Grafana | http://localhost:3000 |

Учётные данные администратора задаются переменными `ADMIN_USERNAME` и
`ADMIN_PASSWORD` в `docker-compose.yml`, подключение к БД — `DATABASE_URL`.
Для локального запуска без Docker используйте `.env.example` в `database/` и
`main_server/`.

## API

База данных (`database/`):

| Метод | Путь | Назначение |
|---|---|---|
| `POST` | `/user/create/user` | создать пользователя и выпустить секрет |
| `GET` | `/user/get/user/{user_id}` | карточка пользователя |
| `GET` | `/user/get/key/properties/user/{user_id}` | секрет и признак активности |
| `GET` | `/user/get/all/users` | список пользователей |
| `PUT` | `/user/update/user/{user_id}` | обновить пользователя или срок действия |
| `DELETE` | `/user/delete/user/{user_id}` | удалить пользователя |

Сервер (`main_server/`):

| Метод | Путь | Назначение |
|---|---|---|
| `POST` | `/server/chek/password` | проверка `user_id`, `entropy`, `key` |
| `GET` | `/server/admin/login` | страница входа в админ-панель |
| `POST` | `/server/admin/login` | аутентификация администратора |
| `GET` | `/server/admin` | админ-панель |

## Эмуляторы

```bash
# из корня репозитория
python3 emulator/card.py     # печатает id, entropy и вычисленный ключ
python3 emulator/reader.py   # ввод id, энтропии и пароля, отправка в заглушку
```

`reader.py` пока является заглушкой: данные не уходят на `main_server`, а
выводятся в stdout. `card.py` использует секрет из `crypto/secret.txt`.

## Статус проекта

Реализованы база данных, API базы данных, API сервера, криптографический
алгоритм, процесс аутентификации и веб-интерфейс админ-панели. Эмуляторы
карты и ридера находятся в зачаточном состоянии, часть функций панели и
сетевое взаимодействие ридера с сервером — в планах. Это учебный прототип
этапа 2 КТ, а не финальный продукт хакатона.

Материалы кейса: [Итоги по кейсу КТ3 (PDF)](https://github.com/user-attachments/files/22169370/_.3.pdf).

## Скриншоты

![Интерфейс](https://github.com/user-attachments/assets/910bc7fc-2d8d-4f5a-b526-8bdd09bcff7b)

<details>
<summary>Показать остальные скриншоты</summary>

![Скриншот 2](https://github.com/user-attachments/assets/c10c5bdb-bf98-4ea5-a1a2-196d30192ca2)
![Скриншот 3](https://github.com/user-attachments/assets/66438171-ee92-4beb-93bf-809bbfce1ae7)
![Скриншот 4](https://github.com/user-attachments/assets/10f1ddaf-2354-482b-befa-d9706e9efe9a)
![Скриншот 5](https://github.com/user-attachments/assets/88c14690-0b25-4e46-93f6-13f7fc3c6e42)
![Скриншот 6](https://github.com/user-attachments/assets/39894a36-fb38-47ad-8daf-9f2f2e0475a9)
![Скриншот 7](https://github.com/user-attachments/assets/6b07ee2e-5ea3-4910-b7f1-de1b777117c5)
![Скриншот 8](https://github.com/user-attachments/assets/b9152999-4142-497e-a8e8-989e1252087c)
![Скриншот 9](https://github.com/user-attachments/assets/2c19a3de-3380-45b7-b30e-483aa2edace6)
![Скриншот 10](https://github.com/user-attachments/assets/c8ab0e4e-f858-4622-91fb-ecfdaa6df2eb)

</details>

## Лицензия

MIT — см. [LICENSE](LICENSE).
