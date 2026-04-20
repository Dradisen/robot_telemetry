# Телеметрия роботов с MQTT

## Обзор

- Использован Django + Django Channels backend
- Использован React/TypeScript (Ant.Design)
- Реализован тестировочный скрипт (10–50 robots publishing to MQTT)
- Использованы контейнеры для работы сервисов

---

## Файловая структура

```
Telemetry/
├── backend/
│   ├── config/ - настройка конфигурации
│   │   ├── settings/
│   │   │   ├── base.py
│   │   │   └── environments.py
│   │   ├── asgi.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── telemetry/ - базовое приложение
│   │   ├── services/ - сервисы
│   │   │   ├── alerts.py        
│   │   │   ├── buffer_flusher.py
│   │   │   ├── consumers.py     
│   │   │   └── mqtt_consumer.py 
│   │   ├── migrations/
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── BatteryChart.tsx
│   │   │   └── AlertsPanel.tsx
│   │   ├── hooks/
│   │   │   ├── useWebSocket.ts
│   │   │   ├── useAlertWebSocket.ts
│   │   │   └── usePingPong.ts
│   │   ├── context/
│   │   │   └── TelemetryContext.tsx
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── types.ts
│   │   └── enums.ts
│   ├── index.html
│   ├── nginx.conf
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── package.json
│   └── Dockerfile
├── simulator/
│   ├── simulator.py
│   ├── requirements.txt
│   └── Dockerfile
├── mosquitto/
│   └── mosquitto.conf
├── docker-compose.yml
├── .env.example
└── TASK.md
```

---

## Тесты

- Основной запуск: `docker-compose up --build`
- Запуск скрипта симуляции: `docker-compose --profile=simulator up simulator` (`ROBOT_COUNT=20`)
- Адрес доступа `http://localhost:3000`
  
- Тесты:
  - [ ] Телеметрия отображается на панели управления примерно через 1 секунду
  - [x] Графики заряда батареи обновляются в режиме реального времени
  - [x] Оповещение создается и отправляется, когда заряд батареи < 10%
  - [x] Отсутствие штормов записи в базу данных (только пакетная вставка)
  - [x] Фронтенд остается отзывчивым при скорости публикации 50 роботов/100 мс
  - [x] Переподключение работает после перезапуска брокера MQTT

---



## Дизайн архитектуры/решения

| Проблема | Решение |
|---------|----------|
| Высокая частота сообщений | задействован asyncio.Queue buffer + bulk_create на каждые `N` сек, заданный в конфигурации |
| Нагрузка на WebSocket | Для клиентов 1s throttle в TelemetryConsumer |
| React re-render | useReducer, throttle на уровне WS hook |
| Большой список 50+ строк | задействован Ant Design Table с виртуализацией таблицы при +50 строк |
| MQTT/WS переподключение | Переподключение с backoff с возрастающей задержкой |

### Docker Compose структура (`docker-compose.yml`)

| Сервис | Образ | Purpose |
|---------|-------|---------|
| `db` | `postgres:16` | База |
| `redis` | `redis:7` | редис для django channels |
| `mqtt` | `eclipse-mosquitto:2` | MQTT брокер |
| `backend` | Custom Dockerfile | основной бекенд |
| `simulator` | Custom Dockerfile | тестировочный скрипт |
| `frontend` | Custom Dockerfile | фронтенд |

### TODO (Не сделано)

- стандартизировать ошибки
- Реализация пагинации
- Написать тесты
- Местами повторяющиеся код на фронтенте, не хватило времени на приведение в порядок
- Можно улучшить сервисный код
- Доработать визуал админки django
- Стандартизировать использование окружений переменных
