# Лабораторная работа №6
**Вариант:** 4 — California Housing
**Дата:** 2026-12-21
**Модель:** регрессия MedHouseVal
**Признаки:** MedInc, HouseAge, AveRooms, AveBedrms, Population, AveOccup, Latitude, Longitude

## Версии моделей

|    |     rmse |      mae |       r2 |
|:---|---------:|---------:|---------:|
| v1 | 0.745342 | 0.533138 | 0.57606  |
| v2 | 0.76213  | 0.51202  | 0.556747 |

## Адреса сервиса

| Метод | Адрес | Назначение |
|---|---|---|
| GET | /health | Состояние сервиса |
| POST | /predict | Предсказание MedHouseVal |
| GET | /metrics | Метрики запросов |
| GET | /models | Реестр версий и хеши |
| POST | /promote/{version} | Продвижение версии |
| POST | /rollback | Откат |

## Контрактные проверки

| case          |   expected |   actual | detail                                                                                                                                                                                                             |
|:--------------|-----------:|---------:|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| valid         |        200 |      200 | nan                                                                                                                                                                                                                |
| missing_field |        422 |      422 | [{'type': 'missing', 'loc': ['body', 'MedInc'], 'msg': 'Field required', 'input': {'HouseAge': 25, 'AveRooms': 5.2, 'AveBedrms': 1.1, 'Population': 800, 'AveOccup': 3.0, 'Latitude': 37.5, 'Longitude': -122.2}}] |
| wrong_type    |        422 |      422 | [{'type': 'float_parsing', 'loc': ['body', 'MedInc'], 'msg': 'Input should be a valid number, unable to parse string as a number', 'input': 'abc'}]                                                                |
| out_of_range  |        422 |      422 | [{'type': 'less_than_equal', 'loc': ['body', 'Latitude'], 'msg': 'Input should be less than or equal to 42', 'input': 90, 'ctx': {'le': 42.0}}]                                                                    |
| extra_field   |        422 |      422 | [{'type': 'extra_forbidden', 'loc': ['body', 'unknown'], 'msg': 'Extra inputs are not permitted', 'input': 1}]                                                                                                     |

## Нагрузочное тестирование

| endpoint      |   requests |   errors |   success_rate |   elapsed_seconds |
|:--------------|-----------:|---------:|---------------:|------------------:|
| GET /health   |        100 |        0 |              1 |         0.0671291 |
| POST /predict |        100 |        0 |              1 |         0.092696  |
| GET /metrics  |        100 |        0 |              1 |         0.0651359 |
| GET /models   |        100 |        0 |              1 |         0.0630291 |

## Переключение и откат

```json
{
  "total_requests": 1000,
  "successful_requests": 1000,
  "failed_or_lost_requests": 0,
  "success_rate": 1.0,
  "elapsed_seconds": 0.9005309659987688,
  "promote_status": 200,
  "rollback_status": 200,
  "active_after_rollback": "v1"
}
```

## Проверка целостности

Несовпадающий хеш отклонён: **True**.

## Автоматические тесты

```text
[32m.[0m[32m.[0m[32m.[0m[32m                                                                      [100%][0m
[32m[32m[1m3 passed[0m[32m in 0.05s[0m[0m


```

## Вывод

Реализован FastAPI-сервис для регрессионной модели California Housing.
Входные данные проверяются Pydantic. Реестр хранит версии моделей, SHA-256,
метрики и историю статусов. Переключение и откат выполняются без остановки
сервиса. Мониторинг сохраняет текстовые метрики и график.
