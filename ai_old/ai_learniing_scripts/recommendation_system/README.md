# Book Recommendation System (NCF)

Готовые скрипты для regression-обучения Neural Collaborative Filtering на
prepared ratings Parquet. Работаем только с очищенными входами; SQLite и
повторная очистка не используются. Команды ниже выполняются из каталога
`recommendation_system` в PowerShell.

## Предположения и ограничения

- `rating_key` — порядковый ключ, а не подтверждённая временная метка. Этап
  инспекции проверяет его уникальность, пропуски, монотонность в порядке файла
  и монотонность внутри пользователя. Если проверки не подтверждают порядок,
  leave-one-out остаётся детерминированным, но не считается хронологическим.
- `user_idx`/`book_idx` должны быть плотными с нуля; mapping pickle должен
  соответствовать данным. Индексы никогда не перестраиваются.
- Модель не использует `label`, авторов или метаданные книг как признаки.
  Метаданные участвуют только в отображении результатов рекомендаций.
- Python 3.10+, PyTorch 2.x (CUDA опционально). На CPU обучение поддержано,
  но будет медленным. CUDA AMP включён конфигурацией; значения VRAM, скорости,
  времени, числа параметров и метрик записываются только после фактического
  запуска, здесь никакие результаты не приводятся.

## Установка

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Исходные prepared-файлы в этом workspace лежат в `../cleaned_data`.
Временные и финальные результаты сохраняются в `artifacts/`, исключённый из git.

## Команды по шагам

1. Инспекция схем, плотных индексов, mapping, уникальности взаимодействий,
   распределений и внутренних признаков порядка:

   ```powershell
   python -m src.inspect_data --data-dir ..\cleaned_data --artifacts-dir artifacts
   ```

   Результат: `artifacts/data_report.json`, `artifacts/data_report.md`.

2. Разбиение по последним двум взаимодействиям пользователя. Для совпавших
   `rating_key` tie-break — `book_idx` по возрастанию. Эта логика детерминирована;
   хронологический смысл зависит от вердикта инспекции.

   ```powershell
   python -m src.data.split --input ..\cleaned_data\ratings_cleaned.parquet --output-dir artifacts\split --mode leave_one_out --seed 42 --report artifacts\data_report.json
   ```

   Альтернативы `--mode global_time_split` (глобальные 80/10/10 по
   `rating_key`) и `--mode random_split` (явно предупреждает о temporal leakage).
   Split metadata хранит размеры, checksum, число отсутствующих в train книг и
   пользователей, режим и порядок. Перед train/evaluate/recommend метаданные и
   SHA-256 всех трёх файлов проверяются.

3. Обязательно smoke-проверка примерно на 100k train-взаимодействий и максимум
   две эпохи. Валидация выполняется на val:

   ```powershell
   python -m src.train --config configs/default.yaml --data-dir artifacts\split --artifacts-dir artifacts\run_smoke --smoke
   ```

   Только если smoke завершился успешно и потребление памяти подходит, полный
   запуск (без `--smoke`):

   ```powershell
   python -m src.train --config configs/default.yaml --data-dir artifacts\split --artifacts-dir artifacts\run_ncf
   ```

   Resume только с checkpoint, созданным для в точности того же split:

   ```powershell
   python -m src.train --config configs/default.yaml --data-dir artifacts\split --artifacts-dir artifacts\run_ncf --resume artifacts\run_ncf\last.pt
   ```

   В `history.jsonl`, `metrics.csv`, `manifest.json`, `best.pt` и `last.pt`
   сохраняются метрики, параметры, устройство, seed и состояния optimizer,
   scheduler, scaler и модели. Weight decay не применяется к embedding tables.
   Отчёт тренировки выводит число параметров по категориям, throughput и
   фактический GPU peak memory.

4. Оценка рейтингов и full-catalog ranking (требует явной обученной модели):

   ```powershell
   python -m src.evaluate --model artifacts\run_ncf\best.pt --data-dir artifacts\split --artifacts-dir artifacts\run_ncf --relevance-policy implicit --max-ranking-users 20000
   ```

   `rating_gte_4` считает тестовые рейтинги 4–5 релевантными, а 1–3 исключает
   из кандидатов данного пользователя. Default `implicit` считает релевантными
   все отложенные книги. Кандидаты — все книги, встретившиеся в train; для
   теста маскируются train+val книги. Exact NCF scoring выполняется плитками
   user × book, полная матрица оценок не создаётся. По умолчанию детерминированно
   выбирается максимум 20k участников; это и seed явно записаны в `eval_test.json`.
   При single-target leave-one-out Recall@K и HitRate@K совпадают, а
   Precision@K = Recall@K/K — эти связи помечены в отчёте.

5. Рекомендация по исходному `user_key` (возвращает CSV; для JSON задайте
   `--output recommendations.json`):

   ```powershell
   python -m src.recommend --model artifacts\run_ncf\best.pt --data-dir ..\cleaned_data --split-dir artifacts\split --user-key 12345 --top-k 10 --output artifacts\recommendations.csv
   ```

   Пакетно: вместо `--user-key` используйте `--users-file users.csv` или
   `users.parquet` с колонкой `user_key`. Неизвестный пользователь вызывает
   понятную cold-start ошибку. `--fallback-popular` явно разрешает popularity
   fallback для неизвестного пользователя. Экспорт таблиц embeddings и
   mappings: `--export-embeddings artifacts\embeddings`.

6. Тесты используют только синтетические данные:

   ```powershell
   python -m pytest -q
   ```

## Модель, протокол и смысл метрик

NCF использует плотные user/book embeddings (D=64), отдельные смещения и MLP
`2D → 128 → 64 → 32 → 1`. Для regression выход линейный: смещение инициализируется
средним rating обучающей части; никаких градиентно-обнуляющих clamp в `forward`
нет. Диапазон 1..5 применяется к прогнозам на inference/метриках. `mf_only`
доступен как упрощённая модель. `ranking_head` и BCE logits независимы от
regression выхода.

Training objective по умолчанию `regression` на наблюдаемых rating с MSE (или
Huber). Отдельный `training.objective: ranking` использует только train ratings
>=4 как positive, BCEWithLogits и настраиваемые `negatives_per_positive`.
Negative sampler исключает train, val и test пары и не строит плотную матрицу;
в регрессионном режиме негативы не генерируются.

**MNAR:** пользовательские оценки наблюдаемы неслучайно. MSE на просмотренных/
оценённых книгах не эквивалентен ранжированию всех книг. Поэтому результаты
регрессии и full-catalog ranking — разные протоколы. Ranking по implicit
relevance также не доказывает причинное предпочтение; popularity bias,
selection bias и cold start остаются ограничениями collaborative-only модели.
Константный baseline — средний рейтинг train; модель, которая его не обгоняет
на test RMSE/MAE, не демонстрирует улучшение прогноза рейтинга.

## Тестирование и реальные данные

Тесты покрывают disjoint split, candidate исключения held-out объектов,
ручной пример Recall/NDCG/MRR, seen-mask, model forward, state_dict round-trip
и negative sampling. Они не заменяют запуск smoke на локальном железе. Данные
содержат десятки миллионов строк; pandas-разбиение и проверка полного датасета
могут потребовать существенной RAM и диска. Сначала проверьте доступную память,
не запускайте полный train до успешного smoke. Ни метрики, ни VRAM, ни runtime
на реальном датасете заранее не заявлены.
