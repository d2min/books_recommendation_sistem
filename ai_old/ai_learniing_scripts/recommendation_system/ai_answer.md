# Структура проекта `recommendation_system`

Все команды ниже рассчитаны на запуск в **PowerShell из корня проекта**
`recommendation_system` — каталога, в котором лежат `README.md`, `requirements.txt`
и папки `src`, `configs`, `artifacts`. Относительные пути в командах отсчитываются
именно от этого каталога.

## Дерево проекта

```text
recommendation_system\
|-- README.md
|-- requirements.txt
|-- .gitignore
|-- check_gpu.py
|-- ai_answer.md
|-- configs\
|   |-- default.yaml
|   `-- smoke_medium.yaml
|-- src\
|   |-- __init__.py
|   |-- inspect_data.py
|   |-- train.py
|   |-- evaluate.py
|   |-- recommend.py
|   |-- metrics.py
|   |-- data\
|   |   |-- __init__.py
|   |   |-- dataset.py
|   |   |-- negative_sampling.py
|   |   `-- split.py
|   |-- models\
|   |   |-- __init__.py
|   |   `-- ncf.py
|   `-- utils\
|       |-- __init__.py
|       |-- config.py
|       |-- logging.py
|       `-- seed.py
|-- tests\
|   |-- test_model_data_metrics.py
|   `-- test_stage_a.py
`-- artifacts\
    |-- data_report.json
    |-- data_report.md
    |-- split\
    |   |-- train.parquet
    |   |-- val.parquet
    |   |-- test.parquet
    |   |-- meta.json
    |   |-- user_mapping.pkl
    |   `-- book_mapping.pkl
    |-- run_smoke\
    |   |-- best.pt
    |   |-- last.pt
    |   |-- history.jsonl
    |   |-- metrics.csv
    |   |-- manifest.json
    |   |-- eval_test.json
    |   `-- recommendations.csv
    |-- run_smoke_gpu\
    |   |-- best.pt
    |   |-- last.pt
    |   |-- history.jsonl
    |   |-- metrics.csv
    |   `-- manifest.json
    `-- run_smoke_medium\
        |-- best.pt
        |-- last.pt
        |-- history.jsonl
        |-- metrics.csv
        `-- manifest.json
```

В `artifacts\split` сейчас также лежат копии `user_mapping.pkl` и
`book_mapping.pkl`. Сам скрипт `split` создаёт только три parquet-файла и
`meta.json`; исходные mapping-файлы хранятся в `..\cleaned_data` и нужны
инспекции/рекомендациям.

`__pycache__`, `.pytest_cache` и локальное виртуальное окружение `.venv` могут
появляться после запуска и не являются исходными файлами проекта. `artifacts\`
исключена из git; перечисленные там файлы — результаты уже выполненных запусков
в текущем workspace, а не обязательные исходники.

## Назначение каталогов и необходимые входные файлы

- **`src\`** — код приложения. Запускаемые модули: `src.inspect_data`,
  `src.data.split`, `src.train`, `src.evaluate`, `src.recommend`.
  `src.models\ncf.py` содержит NCF-модель, `src.data\` — загрузку данных,
  разбиение и negative sampling, `src.utils\` — чтение конфигурации,
  логирование и seed.
- **`configs\`** — YAML-конфигурации. `default.yaml` — основной конфиг обучения
  и оценки: параметры модели, режим обучения и имена split-файлов.
  `smoke_medium.yaml` — альтернативный конфиг с увеличенным лимитом smoke-данных
  и параметрами batch/оценки.
- **`artifacts\`** — отчёты инспекции, подготовленный split, чекпойнты,
  метрики и выходные рекомендации. Папки создаются/заполняются командами ниже.
- **`tests\`** — тесты на синтетических данных.
- **`requirements.txt`** — зависимости Python; `.gitignore` исключает
  `artifacts\`, кэш Python и pytest.
- **`check_gpu.py`** — отдельная проверка доступности CUDA.

Подготовленные данные находятся **не в корне проекта**, а рядом с ним:

```text
ai_learniing_scripts\
|-- cleaned_data\
|   |-- ratings_cleaned.parquet
|   |-- books_cleaned.parquet
|   |-- user_mapping.pkl
|   `-- book_mapping.pkl
`-- recommendation_system\
```

В workspace сейчас именно такая раскладка. Если перенести `recommendation_system`,
укажите фактический путь к `cleaned_data` в `--data-dir` и входной parquet в
`--input`. В `ratings_cleaned.parquet` необходимы поля `rating_key`, `user_key`,
`book_key`, `rating`, `user_idx`, `book_idx`; индексы должны быть плотными,
начинаться с нуля и соответствовать mapping-файлам. `books_cleaned.parquet`
содержит каталог книг и используемые для отображения метаданные.

## Создание окружения (один раз)

Из корня проекта:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

При открытии нового PowerShell активируйте окружение снова:

```powershell
.\.venv\Scripts\Activate.ps1
```

Если PowerShell запрещает запуск скрипта активации, можно использовать Python
окружения напрямую: `.\.venv\Scripts\python.exe -m src.inspect_data ...`.

## Запуск скриптов по порядку

### 1. Инспекция данных

Читает parquet и оба mapping-файла из соседнего `cleaned_data`; сохраняет отчёт
в `artifacts\`:

```powershell
python -m src.inspect_data --data-dir ..\cleaned_data --artifacts-dir artifacts
```

Результаты: `artifacts\data_report.json` и `artifacts\data_report.md`.
Инспекция проверяет схемы, пропуски, индексы, mapping, дубликаты и признаки
временного порядка `rating_key`.

### 2. Разбиение на train/validation/test

```powershell
python -m src.data.split --input ..\cleaned_data\ratings_cleaned.parquet --output-dir artifacts\split --mode leave_one_out --seed 42 --report artifacts\data_report.json
```

Результаты: `artifacts\split\train.parquet`, `val.parquet`, `test.parquet` и
`meta.json`. Для этого проекта ожидаемый стандартный режим — `leave_one_out`.
Также поддерживаются `global_time_split` и `random_split`; последний предупреждает
о риске временной утечки. Split сверяется по SHA-256 перед обучением, оценкой и
рекомендациями. Если менять источник, режим или seed, используйте новый
`--output-dir`, а не каталог с уже существующим несовместимым `meta.json`.

### 3. Обучение

Сначала запустите короткий smoke-test (до двух эпох и примерно до 100 000
train-строк). Использован новый каталог, чтобы не перезаписать находящиеся сейчас
в workspace результаты `artifacts\run_smoke`:

```powershell
python -m src.train --config configs\default.yaml --data-dir artifacts\split --artifacts-dir artifacts\run_smoke_new --smoke
```

После успешного smoke-test запускайте полное обучение:

```powershell
python -m src.train --config configs\default.yaml --data-dir artifacts\split --artifacts-dir artifacts\run_ncf
```

Модель и логи появятся в выбранной папке результатов: `best.pt`, `last.pt`,
`history.jsonl`, `metrics.csv`, `manifest.json`. `best.pt` — чекпойнт с лучшей
валидационной метрикой. Для продолжения обучения с checkpoint, созданного для
**того же самого split**:

```powershell
python -m src.train --config configs\default.yaml --data-dir artifacts\split --artifacts-dir artifacts\run_ncf --resume artifacts\run_ncf\last.pt
```

Обучение на CPU поддерживается, но может быть медленным; сначала проверьте
доступную память и выполните smoke-test.

### 4. Оценка модели

Оценку запускайте после обучения, указав фактический checkpoint. Для полного
обучения выше:

```powershell
python -m src.evaluate --model artifacts\run_ncf\best.pt --data-dir artifacts\split --artifacts-dir artifacts\run_ncf --relevance-policy implicit --max-ranking-users 20000
```

Отчёт записывается в `artifacts\run_ncf\eval_test.json`. `implicit` считает
отложенные книги релевантными; альтернативный `rating_gte_4` считает релевантными
только тестовые рейтинги не ниже 4. Если полного обучения ещё нет, в workspace
уже имеется smoke-checkpoint `artifacts\run_smoke\best.pt`; для оценки именно его
используйте `--model artifacts\run_smoke\best.pt --artifacts-dir artifacts\run_smoke`.

### 5. Получение рекомендаций

```powershell
python -m src.recommend --model artifacts\run_ncf\best.pt --data-dir ..\cleaned_data --split-dir artifacts\split --user-key 12345 --top-k 10 --output artifacts\recommendations.csv
```

`12345` — пример: замените его на существующий исходный `user_key` из
`cleaned_data`; для неизвестного пользователя без fallback скрипт сообщит об
ошибке cold start. Результат будет в `artifacts\recommendations.csv`. Расширение
`.json` переключает формат на JSON, например:

```powershell
python -m src.recommend --model artifacts\run_ncf\best.pt --data-dir ..\cleaned_data --split-dir artifacts\split --user-key 12345 --top-k 10 --output artifacts\recommendations.json
```

Для пакетной выдачи замените `--user-key 12345` на `--users-file users.csv`
(или `users.parquet`) с колонкой `user_key`. Файл пользователей должен лежать по
указанному пути, например в корне проекта. `--fallback-popular` явно разрешает
популярностный fallback для неизвестных пользователей. Для экспорта embeddings
и mappings добавьте, например, `--export-embeddings artifacts\embeddings`.

### Дополнительные команды

Проверка CUDA:

```powershell
python check_gpu.py
```

Тесты:

```powershell
python -m pytest -q
```

## Важные замечания по интерпретации

`rating_key` — детерминированный ключ, но не гарантированная временная метка.
Ориентируйтесь на вердикт инспекции перед тем, как трактовать leave-one-out как
хронологическую оценку. Модель обучается на рейтингах и collaborative-факторах;
metadata книг используется для отображения результата, а не как признаки
обучения. RMSE/MAE рейтингов и метрики ранжирования измеряют разные протоколы.
