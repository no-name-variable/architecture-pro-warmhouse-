# Project_template

Это шаблон для решения проектной работы. Структура этого файла повторяет структуру заданий. Заполняйте его по мере работы над решением.

# Задание 1. Анализ и планирование

### 1. Описание функциональности монолитного приложения

**Управление отоплением:**

- Пользователи могут создавать датчики температуры для различных комнат (Living Room, Bedroom, Kitchen)
- Система поддерживает полный CRUD для датчиков: создание, просмотр, обновление, удаление
- Пользователи могут обновлять значения и статус датчиков вручную через PATCH-запрос
- Каждый датчик привязан к конкретной локации и имеет тип, единицу измерения и статус (active/inactive)

**Мониторинг температуры:**

- Пользователи могут получать актуальные показания температуры из любой комнаты
- Система автоматически запрашивает данные с внешнего Temperature API при получении списка датчиков
- При запросе конкретного датчика типа `temperature` его показания обновляются в реальном времени из внешнего API
- Доступен отдельный эндпоинт для получения температуры по названию локации

### 2. Анализ архитектуры монолитного приложения

| Характеристика | Описание |
|---|---|
| **Язык** | Go (Golang) 1.22 |
| **Веб-фреймворк** | Gin |
| **База данных** | PostgreSQL 16 (через pgx/pgxpool) |
| **Архитектура** | Монолит, слоистая архитектура (handlers → services → db → models) |
| **API-стиль** | REST/HTTP, JSON |
| **Внешние зависимости** | Temperature API (HTTP-клиент) |
| **Контейнеризация** | Docker (multi-stage build), Docker Compose |
| **Порт** | 8080 |

Взаимодействие между компонентами:
- **handlers** принимают HTTP-запросы, вызывают методы **db** и **services**
- **db** напрямую работает с PostgreSQL через connection pool (pgxpool)
- **services/temperature_service** делает HTTP-запросы к внешнему Temperature API
- Все компоненты находятся в одном процессе и разделяют общий контекст

### 3. Определение доменов и границы контекстов

**Домен 1: Управление датчиками (Sensor Management)**
- Ответственность: CRUD-операции с датчиками, хранение метаданных
- Сущности: Sensor, SensorCreate, SensorUpdate
- Границы: работа с таблицей `sensors`, регистрация и конфигурация датчиков

**Домен 2: Мониторинг температуры (Temperature Monitoring)**
- Ответственность: получение показаний температуры в реальном времени
- Сущности: TemperatureResponse (value, location, timestamp)
- Границы: взаимодействие с внешними датчиками/API, обработка показаний

**Домен 3: Управление отоплением (Heating Control)**
- Ответственность: управление отопительными зонами и расписаниями (в текущей реализации не выделен явно, но подразумевается названием системы WarmHouse)
- Сущности: HeatingZone, HeatingSchedule
- Границы: целевая температура, режимы работы, расписания

### Домены To Be (целевое состояние)

**Домен 1: Управление датчиками (Sensor Management)**
- Выделен в самостоятельный микросервис (Go/Gin)
- Собственная база данных (Sensor DB)
- Публикует события SensorCreated / SensorDeleted через RabbitMQ
- REST API для CRUD-операций

**Домен 2: Мониторинг температуры (Temperature Monitoring)**
- Выделен в самостоятельный микросервис (Python/FastAPI)
- Собственная база данных (Temperature DB) для хранения истории показаний
- Телеметрия с IoT-датчиков поступает **асинхронно через MQTT** (вместо синхронного HTTP-опроса)
- Публикует события TemperatureUpdated через RabbitMQ
- REST API для запросов пользователя

**Домен 3: Управление отоплением (Heating Control)**
- Выделен в самостоятельный микросервис (Go/Gin)
- Собственная база данных (Heating DB) для зон и расписаний
- Подписан на события температуры из RabbitMQ для автоматической регулировки
- REST API для управления зонами и расписаниями

**Инфраструктурные компоненты (To Be):**
- API Gateway (Nginx) — единая точка входа, маршрутизация
- MQTT Broker (Mosquitto) — асинхронный сбор телеметрии с IoT-датчиков
- Message Broker (RabbitMQ) — асинхронное взаимодействие между сервисами

### 4. Проблемы монолитного решения

- **Тесная связанность компонентов:** обработчик `GetSensors` напрямую вызывает и БД-операции, и внешний HTTP-клиент — при отказе Temperature API замедляется отдача всего списка датчиков
- **Единая точка отказа:** падение монолита делает недоступными все функции системы — и управление датчиками, и мониторинг температуры
- **Невозможность независимого масштабирования:** Temperature API может быть узким местом (частые запросы к датчикам), но масштабировать его отдельно от CRUD-логики нельзя
- **Общая база данных:** все домены используют одну БД и одну схему, что затрудняет независимую эволюцию моделей данных
- **Сложность деплоя:** любое изменение (даже в одном обработчике) требует пересборки и перезапуска всего приложения

### 5. Визуализация контекста системы — диаграмма С4

https://github.com/no-name-variable/architecture-pro-warmhouse-/tree/warmhouse/schemas/c4_diagrams/context.puml

# Задание 2. Проектирование микросервисной архитектуры

**Диаграмма контейнеров (Containers)**

https://github.com/no-name-variable/architecture-pro-warmhouse-/tree/warmhouse/schemas/c4_diagrams/containers.puml

**Диаграмма компонентов (Components)**

https://github.com/no-name-variable/architecture-pro-warmhouse-/tree/warmhouse/schemas/c4_diagrams/components

**Диаграмма кода (Code)**

https://github.com/no-name-variable/architecture-pro-warmhouse-/tree/warmhouse/schemas/c4_diagrams/sensor_code.puml

# Задание 3. Разработка ER-диаграммы

https://github.com/no-name-variable/architecture-pro-warmhouse-/tree/warmhouse/schemas/c4_diagrams/er-diagram.puml

# Задание 4. Создание и документирование API

### 1. Тип API

Для взаимодействия микросервисов используется **REST API (синхронный)** + **Message Broker (асинхронный)**.

**REST API** — для синхронных запросов пользователя (CRUD датчиков, получение температуры):
- Простота реализации и отладки
- Хорошая поддержка инструментами (Swagger, Postman)
- Подходит для запросов «запрос-ответ» с низкой задержкой
- Уже используется в текущем монолите — минимальные изменения для клиентов

**MQTT Broker (Mosquitto)** — для асинхронного сбора телеметрии с IoT-датчиков:
- IoT-датчики публикуют показания температуры в топики `telemetry/{location}`
- Temperature Service подписан на эти топики и обрабатывает данные
- Масштабируется при росте количества датчиков без увеличения нагрузки на REST API

**Message Broker (RabbitMQ/AMQP)** — для асинхронных событий между сервисами:
- Temperature Service публикует события новых показаний
- Heating Service подписан на события температуры для автоматической регулировки
- Sensor Service публикует события создания/удаления датчиков
- Позволяет слабую связанность между сервисами

### 2. Документация API

**Синхронное API (REST/OpenAPI):**

- [Sensor Management API (OpenAPI)](https://github.com/no-name-variable/architecture-pro-warmhouse-/tree/warmhouse/schemas/openapi/sensor-api.yaml)
- [Temperature API (OpenAPI)](https://github.com/no-name-variable/architecture-pro-warmhouse-/tree/warmhouse/schemas/openapi/temperature-api.yaml)

**Асинхронное API (AsyncAPI):**

- [WarmHouse Async API (AsyncAPI)](https://github.com/no-name-variable/architecture-pro-warmhouse-/tree/warmhouse/schemas/openapi/asyncapi.yaml) — описание каналов RabbitMQ (AMQP) и MQTT для взаимодействия между сервисами и IoT-датчиками

# Задание 5. Работа с docker и docker-compose

Реализация находится в директории `apps/`:

1. **temperature-api** (`apps/temperature_api/`) — микросервис на Python/FastAPI, при запросе `/temperature?location=` отдаёт рандомное значение температуры (15.0–30.0 °C). Порт 8081.

2. **Docker** — приложение упаковано в Docker-образ (`apps/temperature_api/Dockerfile`), добавлено в `docker-compose.yml`.

3. **PostgreSQL** — добавлен в `docker-compose.yml` с инициализацией через `./smart_home/init.sql`, healthcheck и persistent volume.

Запуск:
```bash
cd apps
docker-compose up --build -d
```

Проверка:
- Create Sensor: `POST http://localhost:8080/api/v1/sensors` с телом `{"name":"Living Room Temperature","type":"temperature","location":"Living Room","unit":"°C"}`
- Get All Sensors: `GET http://localhost:8080/api/v1/sensors` — при каждом вызове температура будет разной
