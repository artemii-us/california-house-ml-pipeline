California Housing: 20640 строк, 8 признаков, целевая переменная MedHouseVal.

 Train/validation/test: 12384/4128/4128.

 Основная модель: HuberRegressor(alpha=0.1, epsilon=1.1). Контрольная: Ridge(alpha=10.0).
**Схема валидатора**
Расстояние Махаланобиса оценивает близость входных признаков к train-распределению.

 Расхождение предсказаний Huber и Ridge используется как эвристический proxy достоверности регрессии.

 Отказ: `max(distance / distance_threshold, disagreement / confidence_threshold) > 1`.

 Пороги калибруются по квантилю 0.99 на validation.
**Паритет статистик**
Допуск: 1e-08. Результат: PASS.

 {

 "mean_max_abs_diff": 1.4210854715202004e-14,

 "cov_max_abs_diff": 1.9241497284383513e-11,

 "min_max_abs_diff": 0.0,

 "max_max_abs_diff": 0.0

 }
**Метрики валидатора**
mode  precision_reject  recall_reject  false_rejection_rate  roc_auc  rejected_fraction  n_samples

 full          0.995337        0.85375                 0.016 0.924267             0.6862      10000

 chunked          0.995337        0.85375                 0.016 0.924267             0.6862      10000
**Сравнение режимов**
mode  fit_time_seconds  peak_tracemalloc_mb  precision_reject  recall_reject  false_rejection_rate  roc_auc  rejected_fraction  n_samples

 full          0.072105             0.096531          0.995337        0.85375                 0.016 0.924267             0.6862      10000

 chunked          0.001527             0.073158          0.995337        0.85375                 0.016 0.924267             0.6862      10000
**Отрицательные контроли**
scenario  rejection_rate    n

 in_distribution           0.016 2000

 mean_shift           1.000 2000

 foreign_values           1.000 2000

 outliers           0.509 2000

 flipped_target_model           0.906 2000
Инверсия цели проверяется как контроль целостности модели. При реальном инференсе истинная цель неизвестна, поэтому переворот y невозможно непосредственно определить только по X.
**MLflow**
- full run ID: `441cfc290b9a4f8eb002f83c70107e56`
- chunked run ID: `ced9a93e45194450a3e4eaf7a3b62c8a`
**Артефакты и хеш**
- validator_params.npz
- validator_metrics.csv
- validator_scenarios.csv
- validator_comparison.csv
- validator_negative.log
- validator_config.json
- SHA-256 validator_params.npz: `5b4b0af01316581c1fceaf9e83d9bfc524c329ac0c7d9bbefea1ef322432c120`
**Вывод**
Полный и чанковый режимы дают практически одинаковые результаты в пределах заданной погрешности. Надежность отказов оценивается с учетом того, что сравнение моделей является приблизительным, а тестовые сценарии созданы искусственно.
