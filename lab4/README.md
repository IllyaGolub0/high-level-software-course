# Лабораторна робота 4: Завантаження, обробка, аналіз і візуалізація біомедичних сигналів

## Мета роботи

Завантажити, обробити, проаналізувати та візуалізувати біомедичні сигнали ЕКГ
(прямий канал ЕКГ плода та абдомінальні канали), зберегти дані у базі даних
PostgreSQL і виконати частотний аналіз за допомогою цифрового фільтра
Баттерворта.

Датасет: [Abdominal and Direct Fetal ECG Database (PhysioNet, v1.0.0)](https://physionet.org/content/adfecgdb/1.0.0/).

## Структура проєкту

* `lab_adfecgdb.ipynb` — основний Jupyter Notebook з усіма етапами роботи та збереженими результатами виконання.
* `requirements.txt` — список залежностей Python для віртуального середовища.
* `init_db.sql` — SQL-скрипт для створення користувача `python_lect` та бази даних `adfed` у PostgreSQL.
* `abdominal-and-direct-fetal-ecg-database-1.0.0/` — завантажений датасет із PhysioNet (`r01.edf`, `r04.edf`, `r07.edf`, `r08.edf`, `r10.edf` та файли анотацій `.qrs`).
* `signalenv/` — віртуальне середовище Python із встановленими бібліотеками.
* `images/` — збережені графіки візуалізації сигналів, R-піків та частотних компонент.
* `README.md` — опис роботи, інструкції з налаштування та отримані результати.

## Налаштування середовища та запуск

### 1. Віртуальне середовище та ядро Jupyter

```bash
python3 -m venv signalenv
source signalenv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name=signalenv --display-name "Python (venv)"
```

### 2. Налаштування бази даних PostgreSQL та DBeaver

Встановлення та запуск служби PostgreSQL в Ubuntu/WSL:

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl status postgresql
```

Створення користувача та бази даних за допомогою `init_db.sql`:

```bash
sudo -u postgres psql < init_db.sql
```

Або вручну в консолі `psql` (`sudo -i -u postgres` → `psql`):

```sql
CREATE USER python_lect WITH PASSWORD 'python';
CREATE DATABASE adfed OWNER python_lect;
GRANT ALL PRIVILEGES ON DATABASE adfed TO python_lect;
```

Параметри підключення для `SQLAlchemy` та **DBeaver** (PostgreSQL):

* **Host:** `localhost`
* **Port:** `5432`
* **Database:** `adfed`
* **Username:** `python_lect`
* **Password:** `python`

### 3. Запуск Jupyter Notebook

```bash
source signalenv/bin/activate
jupyter notebook
```

У браузері відкрийте `lab_adfecgdb.ipynb` та переконайтеся, що вибрано ядро
**Kernel → Change kernel → Python (venv)**.

Для повторного запуску всього ноутбука з термінала:

```bash
signalenv/bin/jupyter nbconvert --to notebook --execute --inplace lab_adfecgdb.ipynb
```

## Реалізовані етапи

### Обробка файлів `.edf` та збереження в PostgreSQL

Кожен із п'яти файлів датасету (`r01.edf`, `r04.edf`, `r07.edf`, `r08.edf`,
`r10.edf`) зчитується через `pyedflib.EdfReader`. Для кожного запису формується
`pandas.DataFrame` із 5 каналами (`Direct_1`, `Abdomen_1`–`Abdomen_4`) і
стовпцем `timestamp` (у секундах, частота дискретизації 1000 Гц), після чого
таблиці `r01_ecg`–`r10_ecg` записуються у PostgreSQL.

### Попередня обробка таблиці `r01_ecg`

Таблиця `r01_ecg` (перший запис датасету, у методичних вказівках також
позначена як `re01`) зчитується з PostgreSQL через `pd.read_sql_table`.
Нескінченні значення (`Inf`, `-Inf`) замінюються на `NaN`, виконується
перевірка кількості пропусків по кожному стовпцю та очищення через `dropna()`.

### Аналіз даних у `pandas`

Виконано повний набір операцій над очищеним `DataFrame`:

* перегляд перших 5 рядків (`head()`) та описової статистики (`describe()`);
* вибірка абдомінальних каналів `Abdomen_1`–`Abdomen_4`;
* додавання стовпця `Abdomen_mean` із середнім значенням абдомінальних сигналів;
* фільтрація записів за умовою `Direct_1 > 25`;
* групування за цілими секундами (`second`) з обчисленням середніх значень по кожному абдомінальному каналу.

### Числовий аналіз у `NumPy`

* перетворення таблиці сигналів у `NumPy`-масив розмірності `(300000, 5)`;
* обчислення середнього значення та стандартного відхилення кожного каналу;
* нормалізація всіх каналів у діапазон `[-1, 1]`;
* пошук індексів R-піків у прямому каналі `Direct_1` (`scipy.signal.find_peaks`) із перевіркою за еталонними анотаціями `r01.edf.qrs` (`wfdb.read_annotations`) та оцінкою ЧСС плода;
* генерація синусоїдального сигналу частотою ЧСС для порівняння з нормалізованим `Direct_1`.

### Фільтрація сигналу та частотний аналіз

Для перших 2000 точок (2 с) каналу `Abdomen_4` реалізовано цифровий
низькочастотний фільтр Баттерворта 4-го порядку (`cutoff = 50 Гц`,
`fs = 1000 Гц`) із застосуванням `scipy.signal.filtfilt` (нульовий фазовий
зсув). Високочастотна складова отримана як різниця `high_freq = signal - low_freq`.

### Збереження оброблених даних у PostgreSQL

Результуючий `DataFrame` (`timestamp`, `Abdomen_4`, `Abdomen_4_lowpass`,
`Abdomen_4_highpass` — 2000 точок) завантажено в PostgreSQL у таблицю
`r01_ecg_processed` (готово для перегляду у DBeaver або побудови дашборду в
Grafana).

## Результати виконання

### Таблиці у PostgreSQL (`adfed`)

```text
Таблиці у базі даних adfed (schema: public):
   r01_ecg              | рядків:  300000 | розмір: 22 MB
   r01_ecg_processed    | рядків:    2000 | розмір: 144 kB
   r04_ecg              | рядків:  300000 | розмір: 22 MB
   r07_ecg              | рядків:  300000 | розмір: 22 MB
   r08_ecg              | рядків:  300000 | розмір: 22 MB
   r10_ecg              | рядків:  300000 | розмір: 22 MB
```

### Ключова статистика (`r01_ecg`)

```text
Кількість NaN у кожному стовпці після заміни Inf: 0 (300000 рядків збережено)
Рядків із Direct_1 > 25: 70364 (23.45%)
Секундних груп при групуванні: 300

Середнє та стандартне відхилення по каналах (NumPy):
   Direct_1  : mean =   0.3404, std =  43.4154
   Abdomen_1 : mean =   0.0317, std =  20.9468
   Abdomen_2 : mean =   0.0285, std =  27.8754
   Abdomen_3 : mean =   0.0525, std =  15.9862
   Abdomen_4 : mean =   0.0598, std =  19.5943

Знайдено R-піків у Direct_1: 643 (еталонних QRS у r01.edf.qrs: 644)
Перші 10 індексів R-піків: [182, 650, 1117, 1581, 2047, 2512, 2981, 3450, 3918, 4388]
Середній RR-інтервал: 466.88 мс | Оцінена ЧСС плода: 128.51 уд/хв

Фільтрація Abdomen_4 (перші 2000 точок, Butterworth 4-го порядку, cutoff = 50 Гц):
   Оригінальний Abdomen_4 : std = 11.1101, range = [-28.35, 45.75]
   Низькочастотна (<50 Гц): std = 10.8912, частка дисперсії = 96.10%
   Високочастотна (>=50Гц): std = 1.4248, частка дисперсії = 1.64%
```

### Візуалізації

#### 1. Сигнал `Direct_1` та абдомінальні канали (`r01_ecg`)

![Сигнали з таблиці r01_ecg](images/channels_r01.png)

#### 2. Перші 2000 точок сигналу `Abdomen_4`

![Перші 2000 точок сигналу Abdomen_4](images/abdomen4_2000.png)

#### 3. Порівняння `Abdomen_4` та його високочастотної складової

![Abdomen_4 та високочастотна складова](images/abdomen4_highfreq.png)

#### 4. Декомпозиція `Abdomen_4` на низькочастотну та високочастотну компоненти

![Декомпозиція Abdomen_4](images/abdomen4_components.png)

#### 5. Аналіз у NumPy: R-піки `Direct_1` та порівняння із синусоїдою

![R-піки Direct_1 та порівняння із синусоїдою](images/numpy_analysis.png)

## Використані інструменти

* **Python 3.12** (`venv` / `signalenv`) та **Jupyter Notebook** (`ipykernel`)
* **PostgreSQL** (`SQLAlchemy`, `psycopg2-binary`) та **DBeaver**
* **pyedflib** і **wfdb** для зчитування біомедичних файлів `.edf` та анотацій `.qrs`
* **pandas**, **NumPy**, **SciPy** (`butter`, `filtfilt`, `find_peaks`), **matplotlib**
* **flake8** для контролю відповідності коду стандарту PEP 8
