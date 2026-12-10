Project Path: conveyor-sensor-fault-localization

Source Tree:

```txt
conveyor-sensor-fault-localization
├── Makefile
├── PROJECT_STATE.md
├── README.md
├── docs
│   ├── AUTHOR_TODO.md
│   ├── REPORT.md
│   ├── decisions_log.md
│   └── diagnosis_methods_spec.md
├── paper
│   ├── paper_EN.docx
│   ├── paper_EN.pdf
│   ├── paper_RU_journal_format.docx
│   └── paper_RU_journal_format.pdf
├── plc
│   ├── FB_Plant.st
│   ├── GVL_Counter.st
│   └── PLC_PRG.st
├── protocol
│   └── seeds.json
├── pytest.ini
├── requirements-dev.txt
├── requirements.txt
├── results
│   ├── allphase_501.csv
│   ├── allphase_summary.json
│   ├── b1_check_output.txt
│   ├── b2_check_output.txt
│   ├── b3_output.txt
│   ├── b3_results.csv
│   ├── experiment_log.csv
│   ├── extra_snapshot_checks_output.txt
│   ├── false_alarm_output.txt
│   ├── fig_noise_false_alarms.png
│   ├── fig_noise_isolation.png
│   ├── methods_output.txt
│   ├── mirror_check_output.txt
│   ├── noise_decision.json
│   ├── noise_faulty.csv
│   ├── noise_healthy.csv
│   ├── noise_tau_selection.csv
│   ├── oracle_501.csv
│   ├── oracle_summary.json
│   ├── recorded_logs
│   │   ├── b1_check_output_recorded.txt
│   │   └── b3_output_recorded.txt
│   ├── reproduce_paper_output.txt
│   ├── results.json
│   ├── sweep_results.csv
│   └── two_period_check.csv
├── src
│   ├── allphase.py
│   ├── b0.py
│   ├── b1_check.py
│   ├── b2_check.py
│   ├── b3_sweep.py
│   ├── export_results.py
│   ├── extra_snapshot_checks.py
│   ├── false_alarm.py
│   ├── methods.py
│   ├── mirror.py
│   ├── noise_model.py
│   ├── noise_run.py
│   ├── oracle.py
│   └── reproduce_paper.py
└── tests
    ├── test_allphase_oracle.py
    ├── test_baseline.py
    ├── test_noise_model.py
    └── test_noise_stats.py

```

`Makefile`:

```
# Cross-platform alternative without make: see README, section "Reproduce".
PY ?= python

test:            ## fast tests (seconds)
	$(PY) -m pytest -m "not slow"

test-all:        ## all tests (a few minutes)
	$(PY) -m pytest

reproduce:       ## baseline numbers -> results/results.json, then 57 checks against the paper
	$(PY) src/export_results.py
	$(PY) src/reproduce_paper.py

allphase:        ## S2: all-phase sweep (about 1 minute) -> results/allphase_*.csv/json
	$(PY) src/allphase.py

oracle:          ## S3: oracle diagnoser, ideal model (about 5 minutes)
	$(PY) src/oracle.py

noise:           ## S4: noise study (see docs/decisions_log.md section 12; several minutes)
	$(PY) src/noise_run.py

.PHONY: test test-all reproduce allphase oracle noise

```
`PROJECT_STATE.md`:

```md
# PROJECT_STATE
Last updated: 2026-12-08   Steps S0-S4 done in code and results; paper not yet revised.

## Done
- [x] S0 reproducibility (tests, results.json, scans parameter)
- [x] S1 section 12 AGREED (author instruction "let's go ahead"), edits 1-4, D-NOISE-6/7/8, seeds file
- [x] S2 B0 + all-phase sweep + two-period check (post hoc / pre-specified check)
- [x] S3 oracle benchmark, ideal model (post hoc)
- [x] S4 noise study, realistic setting: Branch 1 (see docs/REPORT.md)

## Next
1. Author: docs/AUTHOR_TODO.md
2. Assistant: revise the manuscript (paper/) from docs/REPORT.md, within the journal page limit
3. Optional: S6 CODESYS check (author), S7 literature search

```
`README.md`:

```md
# English summary (updated 2026-12-08)

Simulation study of locating a faulty discrete sensor on a three-sensor PLC conveyor (CODESYS plant model mirrored in Python).
Baseline rules B1 (sequence), B2 (timers), B3 (combined) are from the original paper. New in this version: B0 (sensor-local watchdog, = B2 without two-sensor alarms), an all-phase sweep (3000 scenarios), an oracle benchmark, and a noise study with tolerances (jitter, speed, sensor delay, extra gap), tuned and tested on separate seeds.

- Results and honest limits: `docs/REPORT.md`. Decisions and pre-specification: `docs/decisions_log.md` (sections 11 and 12). What only the author can do: `docs/AUTHOR_TODO.md`.
- Reproduce (Python 3.12; `pip install -r requirements-dev.txt`):
  - `python -m pytest` (22 tests, about 1 minute) or `python -m pytest -m "not slow"`
  - `python src/export_results.py && python src/reproduce_paper.py` (baseline, 57/57)
  - `python src/allphase.py` (1 min), `python src/oracle.py` (5 min), `python src/noise_run.py` (about 10 min; resumable with `--max-seconds=240`)
- Not done: no CODESYS implementation of B0 or of the noise study; no physical test bench. No license has been chosen.

---

# Локализация неисправных дискретных датчиков на конвейере с управлением от ПЛК

Данный репозиторий содержит исследовательские материалы, посвящённые разработке и оценке методов определения неисправного дискретного датчика в трёхдатчиковой конвейерной системе, управляемой программируемым логическим контроллером (ПЛК).

В исследовании рассматриваются три простых диагностических правила:

- **B1 — правило последовательности (Sequence Rule):** проверяет порядок фронтов сигналов датчиков на соответствие ожидаемой последовательности прохождения изделия.
- **B2 — правило таймеров (Timer Rule):** контролирует длительность состояний ON и временные интервалы между фронтами сигналов с использованием таймеров.
- **B3 — комбинированное правило (Combined Rule):** формирует аварийный сигнал при одновременном срабатывании B1 и B2 и указывает конкретный неисправный датчик только в случае совпадения результатов обеих диагностических правил.

В исследовании использованы 120 сценариев искусственного внесения неисправностей (3 датчика × 2 типа неисправности: stuck-ON/stuck-OFF × 20 моментов внесения неисправности). Каждый сценарий моделировался в течение 3000 циклов сканирования ПЛК.

Модель разработана в среде CODESYS. Её программная реализация на Python была проверена путём сравнения с зарегистрированными результатами выполнения модели в CODESYS.

## Текущий статус исследования

| Этап | Статус |
|---|---|
| Программная модель конвейера на Python | Проверена: 63 из 63 контрольных значений совпадают с 12 зарегистрированными снимками состояния CODESYS (`src/mirror.py`) |
| Первые срабатывания B1 и B2 на 8 зарегистрированных запусках | Проверены на Python: самотестирование B1 и B2 в `src/methods.py` (8 запусков), а также отдельная проверка B1 в `src/b1_check.py` (8 из 8). Скрипт `src/b2_check.py` выводит результаты B2, но не сравнивает их автоматически с ожидаемыми значениями |
| Проверка 120 сценариев (B1, B2, B3) и контроль ложных срабатываний в штатном режиме | Выполнена на Python. Все результаты, представленные в статье, воспроизведены (`src/reproduce_paper.py`, 57 из 57) |
| Реализация и тестирование B1, B2 и B3 непосредственно в CODESYS | **Не выполнено** (решение D-IMPL-1 ожидает утверждения) |
| Эксперименты по влиянию скорости конвейера, времени цикла сканирования и временного джиттера | **Не выполнены** (решения D-PLANT-2 — D-PLANT-7 остаются открытыми) |
| Испытания на физическом экспериментальном стенде | **Не проводились** |

## Структура репозитория

```text
paper/        Исследовательская статья: английская и русская версии
              в форматах DOCX и PDF (журнальное оформление)

src/          Исходный код на Python: модель конвейера, диагностические
              правила, экспериментальные серии и проверочные скрипты

plc/          Фрагменты кода Structured Text из проекта CODESYS
              (FB_Plant, PLC_PRG, GVL)

results/      Результаты выполнения скриптов, журнал экспериментов
              и сохранённые данные экспериментальных запусков

docs/         Спецификация диагностических методов и журнал принятых
              проектных решений (с указанием дат)
```

### Описание исходных файлов

| Файл | Назначение |
|---|---|
| `src/mirror.py` | Программная копия блоков `FB_Plant` и `PLC_PRG` на Python. Содержит 12 проверок соответствия контрольным снимкам состояния CODESYS |
| `src/methods.py` | Реализация диагностических правил B1 и B2, самотестирование по проверенным первым срабатываниям и моделирование 120 сценариев |
| `src/b1_check.py` | Проверка первых срабатываний B1 для каждого зарегистрированного запуска на соответствие прогнозам, приведённым в спецификации |
| `src/b2_check.py` | Вывод первых срабатываний B2 для каждого зарегистрированного запуска с указанием подозреваемых датчиков по правилам E и O. Автоматическое сравнение с ожидаемыми значениями не реализовано; соответствующая проверка включена в самотестирование `methods.py` |
| `src/b3_sweep.py` | Применение комбинированного правила B3 к тем же 120 сценариям |
| `src/false_alarm.py` | Проверка отсутствия ложных срабатываний в штатном режиме на протяжении 50 000 циклов сканирования (около 100 изделий) для всех трёх правил |
| `src/reproduce_paper.py` | Повторное вычисление всех количественных результатов статьи и их автоматическое сравнение со значениями, приведёнными в публикации |
| `src/extra_snapshot_checks.py` | Проверка двух дополнительных снимков состояния CODESYS (run03 на скане 5104 и run04 на скане 39499) по зарегистрированным параметрам |

## Требования

- Python 3.
- Сторонние библиотеки не требуются: используются только стандартные средства Python.

Код тестировался исключительно на Python 3.12.

## Воспроизведение результатов исследования

Клонируйте репозиторий и выполняйте приведённые ниже команды из его корневой директории.

```bash
# 1. Проверка всех численных результатов статьи
# Ожидаемый результат: 57 из 57 проверок PASS
python src/reproduce_paper.py

# 2. Проверка двух дополнительных снимков состояния CODESYS
# Ожидаемый результат: 4 из 4 проверок PASS
python src/extra_snapshot_checks.py

# 3. Повторная генерация файлов с результатами экспериментов
# Перейдите в results/, чтобы CSV-файлы сохранялись в этой директории

cd results

python ../src/mirror.py        > mirror_check_output.txt
python ../src/methods.py       > methods_output.txt
python ../src/b1_check.py      > b1_check_output.txt
python ../src/b2_check.py      > b2_check_output.txt
python ../src/b3_sweep.py      > b3_output.txt
python ../src/false_alarm.py   > false_alarm_output.txt

cd ..
```

Скрипт `methods.py` перед запуском основной серии моделирования выполняет самотестирование. Если проверка завершается неуспешно, выполнение скрипта прекращается.

Повторно сгенерированные файлы `sweep_results.csv` и `b3_results.csv` побайтно совпадают с файлами, полученными в ходе первоначального исследования.

## Описание модели

### Конвейерная система

- **Конвейерная лента:** длина — 1000 мм, скорость движения — 200 мм/с.
- **Период сканирования ПЛК:** 10 мс.
- **Перемещение изделия за один цикл сканирования:** 2 мм.
- **Длина изделия:** 100 мм.
- **Продолжительность одного полного цикла прохождения изделия:** 501 цикл сканирования.
- **Датчики:** S1, S2 и S3 расположены соответственно на отметках 100, 500 и 900 мм.
- **Логика работы датчиков:** датчик находится в состоянии ON, пока изделие перекрывает его чувствительную зону.

### Ожидаемая последовательность сигналов

Для каждого изделия предусмотрена следующая последовательность фронтов сигналов:

| Событие | Описание | Момент возникновения (цикл сканирования) |
|---|---|---:|
| R1 | Передний фронт датчика S1 | 50 |
| F1 | Задний фронт датчика S1 | 100 |
| R2 | Передний фронт датчика S2 | 250 |
| F2 | Задний фронт датчика S2 | 300 |
| R3 | Передний фронт датчика S3 | 450 |
| F3 | Задний фронт датчика S3 | 500 |

### Моделирование неисправностей

Неисправность вводится путём принудительного изменения наблюдаемого сигнала одного датчика с момента заданного цикла сканирования.

Рассматриваются два типа неисправностей:

- **Stuck-ON:** сигнал датчика принудительно устанавливается в состояние ON и остаётся в нём.
- **Stuck-OFF:** сигнал датчика принудительно устанавливается в состояние OFF и остаётся в нём.

При этом физический сигнал датчика не изменяется: модифицируется только сигнал, поступающий в диагностическую систему.

### Формирование экспериментальной выборки

Для каждого из трёх датчиков рассматриваются два типа неисправностей. Момент их внесения изменяется от 25 до 500 циклов сканирования с шагом 25 циклов.

Таким образом, общее количество сценариев составляет:

3 датчика × 2 типа неисправностей × 20 моментов внесения = **120 сценариев**.

Модель оперирует логическими циклами сканирования. Поэтому в текущей реализации не учитываются физические эффекты, связанные с изменением времени цикла ПЛК, задержками датчиков и временным джиттером.

## Основные результаты исследования

В таблице представлены количественные результаты сравнения трёх диагностических правил, полученные в рамках 120 экспериментальных сценариев.

| Показатель | B1 | B2 | B3 |
|---|---:|---:|---:|
| Обнаружение неисправностей | 120 / 120 | 120 / 120 | 120 / 120 |
| Правильное определение датчика (правило E), всего | 82 | 104 | 70 из 74 случаев, в которых был указан датчик |
| — Неисправность stuck-ON | 22 / 60 | 44 / 60 | 10 из 14 случаев, в которых был указан датчик |
| — Неисправность stuck-OFF | 60 / 60 | 60 / 60 | 60 / 60 |

### Интерпретация результатов

Результаты для неисправностей типа stuck-OFF, полученные с использованием правила E, обусловлены самой структурой диагностического алгоритма.

При условии исправности остальных датчиков первое отсутствующее ребро сигнала всегда принадлежит неисправному датчику. Следовательно, результаты 60/60 для stuck-OFF не являются независимой оценкой точности локализации неисправности.

Поэтому наиболее информативными для оценки способности алгоритмов правильно определять неисправный датчик являются результаты для неисправностей типа stuck-ON.

В штатном режиме работы конвейера ни одно из трёх диагностических правил не сформировало ложных аварийных сигналов в ходе проверок продолжительностью 3000 и 50 000 циклов сканирования.

## Зарегистрированные экспериментальные запуски CODESYS

Файл `results/experiment_log.csv` содержит журнал экспериментальных запусков в CODESYS.

В журнал включены восемь зарегистрированных запусков, а также один предварительный тестовый запуск (pilot run), файл которого не был сохранён.

Значения параметров были получены на основании скриншотов и непосредственных наблюдений автора. Отсутствующие данные обозначены как `not recorded`.

Название файла было изменено с `expieriemnts_1.csv` на `experiment_log.csv` для обеспечения соответствия имени, используемому в журнале проектных решений.

## Программная реализация ПЛК

Директория `plc/` содержит фрагменты исходного кода на языке Structured Text (ST) из проекта CODESYS `Conveyor_Research_P2_Work_2.project`.

Сам файл проекта CODESYS в данный репозиторий не включён.

В репозитории представлены следующие компоненты:

- Функциональный блок модели конвейера `FB_Plant`.
- Основная программа `PLC_PRG`.
- Логика внесения неисправностей и обработки фронтов сигналов.
- Объявления глобальных переменных и счётчиков в `GVL`.

Заключительные операторы `END_PROGRAM` и `END_FUNCTION_BLOCK` были добавлены для обеспечения синтаксической завершённости текстовых фрагментов. В первоначальных исходных фрагментах они отсутствовали.

Перед компиляцией необходимо сверить представленные файлы с оригинальным проектом CODESYS.

## Известные ограничения исследования

При интерпретации полученных результатов необходимо учитывать следующие ограничения:

1. **Идеализированная модель конвейера.** В текущей модели не учитываются шумы сигналов датчиков, временной джиттер и допуски таймеров. Погрешность таймеров принята равной нулю.

2. **Отсутствие независимых повторных испытаний.** Каждая конфигурация CODESYS запускалась только с одним моментом внесения неисправности. Повторные запуски с одинаковыми настройками не проводились, поэтому независимые экспериментальные повторности отсутствуют.

3. **Отсутствие реализации диагностических правил в ПЛК.** Правила B1, B2 и B3 проверялись исключительно на Python-модели. Их непосредственное выполнение в ПЛК пока не осуществлялось.

4. **Зависимость результатов от авторской методики.** Диагностические правила B1–B3, а также алгоритм выбора предполагаемого неисправного датчика разработаны автором исследования. Поэтому полученные результаты зависят от принятых определений и логики построения этих правил.

5. **Отсутствие независимой тестовой выборки.** Восемь зарегистрированных запусков CODESYS также использовались на этапе разработки диагностических правил. Следовательно, эти данные не могут рассматриваться как полностью независимая тестовая выборка.

6. **Неполнота экспериментальных данных.** Некоторые журналы запусков содержат неполные сведения. Подробная информация представлена в разделе 10 файла `docs/decisions_log.md`.

## Документация

В репозитории доступны следующие документы:

- `docs/diagnosis_methods_spec.md` — полная спецификация диагностических методов B1 и B2, включая прогнозируемые и экспериментально проверенные результаты.

- `docs/decisions_log.md` — журнал проектных решений с указанием дат их принятия и текущего статуса (agreed, delegated, decided или open).

## Сведения об авторе

**Alnaqeeb Eissa Sadeq Ali Hael**

Студент образовательной программы «Мехатроника»

Южно-Уральский государственный университет (национальный исследовательский университет)

г. Челябинск, Российская Федерация

Электронная почта: eissasadeq19@gmail.com

Библиографические сведения для цитирования работы будут добавлены после принятия статьи к публикации.

## Лицензия

Лицензия на распространение материалов репозитория будет выбрана автором до публикации исследования.
```
`docs\AUTHOR_TODO.md`:

```md
# What only the author can do (cannot be done by the assistant)

1. Delete the GitHub token that was pasted into the chat.
2. Push this repository. Push the commit "S1: section 12 AGREED ..." first and the rest afterwards if you want a visible gap; also deposit docs/decisions_log.md section 12 on OSF (osf.io, "Registrations") and cite it. Until then write "pre-specified in the project repository", not "pre-registered".
3. Supervisor: talk about authorship. If he did no work he goes in the acknowledgments, with his consent.
4. Physical basis of the noise ranges (sensor datasheets, PLC input-filter times; 1 scan = 10 ms = 2 mm). Without it, call the settings "illustrative".
5. Choose a license for the code (none is included on purpose). Journal content license: CC BY 4.0.
6. Latin spelling of your name for the paper (passport form vs transliteration of the Russian form).
7. Ask the editors: Article or Brief communication for a bachelor student; page limits (manuscript was about 31 pages).
8. If you want PLC-level claims: run the CODESYS check yourself (S6); until then the paper is a simulation study.
9. Read docs/REPORT.md and the decisions log until you can explain every choice (FA_max, tau grid, noise model). You will answer reviewers, not the assistant.
10. The manuscript (paper/) still contains the baseline text. It must be revised with the sections in REPORT.md. Ask for this as the next step.

```
`docs\REPORT.md`:

```md
# REPORT: results of steps S0-S4 (generated 2026-12-08)

Everything below is produced by the code in `src/` and stored in `results/`. Nothing was typed in by hand except this text.
Labels follow `docs/decisions_log.md`, section 12: **POST HOC** = idea or prototype seen before the analysis was written; **PRE-SPECIFIED** = rule written and committed before the noise code existed.
This is a **simulation study** (D-SCOPE-1, D-HOLD-1): no result here has been checked in CODESYS except the ideal-model baseline of S0.

## 1. Baseline (S0): unchanged
57 of 57 paper numbers reproduced (`python src/reproduce_paper.py`); 63 of 63 CODESYS snapshot checks; main grid stuck-ON correct sensor: B1 22, B2 44, B3 10 of 60; healthy runs of 3000 and 50 000 scans: 0 alarms. `results/results.json` is byte-identical on every run.

## 2. B0 and the all-phase sweep, ideal model (S2, POST HOC)
B0 = B2 without its three two-sensor alarms (GAP12, GAP23, GAP31). 3000 scenarios, t_f = 2..501.

| method | stuck-ON correct sensor | stuck-OFF correct sensor | median delay from injection (ON / OFF), scans |
|---|---|---|---|
| B0 | 1500 / 1500 | 1500 / 1500 | 51 / 218 |
| B1 | 502 / 1500 | 1500 / 1500 | 0 / 417 |
| B2 | 1099 / 1500 | 1500 / 1500 | 51 / 218 |
| B3 | 201 / 1500 | 1500 / 1500 | 51 / 433 |

Restricted to t_f = 2..500 the counts equal the paper's "every moment" numbers (B1 501, B2 1097, B3 201), which is tested.
**Why B0 wins on stuck-ON:** B2's wrong answers come from its gap alarms, which blame a neighbouring sensor. Removing them removes the errors. This is a property of this plant and of the first-alarm rule, not a new diagnostic method (D-SCOPE-1).

**Two-period check (D-SWEEP-3, pre-specified, result was unknown):** periodicity does NOT hold for every phase. All differences between t_f and t_f + 501 are for sensor 1 and t_f = 2..50 (start-up transient: the first R1 of a run is not checked). Starting from t_f = 51 the outcomes repeat exactly. Second period only (t_f = 503..1002), correct sensor stuck-ON: B0 1500, B1 502, B2 1051, B3 153 of 1500. The paper must say that the primary grid contains these 49 start-up phases per cell.

## 3. Oracle benchmark, ideal model (S3, POST HOC)
3001 hypotheses, horizon 1503 scans. Detection time of the oracle equals first visibility in 3000 of 3000 scenarios (by construction); all faults are localised. Physical delay t_vis - t_f: stuck-ON median 0 (max 50), stuck-OFF median 201 (max 451). Alarm minus t_loc (algorithmic delay, scans): B0 stuck-ON median 51 (range 1 to 51); B1 stuck-ON 0 in 998 of 1500; B0 and B2 stuck-OFF median 1. Two scenarios (sensor 3, stuck-OFF, t_f = 500 and 501) have t_loc 200 scans before t_det: all remaining fault hypotheses already name sensor 3 while "healthy" is not yet excluded. This quirk of the literal definition is reported, not removed. Oracle under noise: not done (D-ORACLE-2).

## 4. Noise study (S4, PRE-SPECIFIED; illustrative, uncalibrated noise)
13 configurations x 8 tolerances (tau = 0, 1, 2, 3, 5, 8, 12, 20 scans; one scan = 10 ms). Tuning runs and test runs use different seeds (`protocol/seeds.json`). Test runs: 10 000 healthy products and 3000 faulty runs per fault level and configuration. FA_max = 1 per 1000 products (delegated value, D-S1-1); the criterion uses the upper end of the Wilson 95 % interval. Algorithms are told the maximum extra gap G_max.

**Headline (realistic setting, configuration 11: jitter 1 scan, speed 1 %, sensor delay 0..1, extra gap 0..10): Branch 1, "B0 dominates".**
tau_0 = 12 chosen on tuning runs. On test runs B0 at tau = 12: 0 false alarms in 10 000 healthy products (upper bound 0.38 per 1000); correct sensor 3000/3000 stuck-ON and 3000/3000 stuck-OFF; median delay 63 scans (stuck-ON) and 228 (stuck-OFF, 95 % interval 219-237). B1: stuck-ON 32.9 % correct; B2 at tau = 12: 72.5 %. McNemar (stuck-ON, exact): B0 better than B1 in 2014 discordant runs against 0, and better than B2 in 825 against 0.

Other settings (test runs, tau chosen on tuning runs):

| configuration | tau_0 | branch | note |
|---|---|---|---|
| zero noise | 0 | 1 | B0 perfect |
| weak (jitter 0.5) | 3 | 1 | |
| jitter 1 | 5 | **3** | tuned tau did not pass the false-alarm bound on fresh runs (upper bound 1.17 per 1000): the tuning/test split mattered |
| jitter 2 | 12 | 1 | |
| jitter 4 | none | 2 | no tau up to 20 meets the criterion |
| speed 1 % | 8 | 1 | |
| speed 3 % | none | 2 | |
| sensor delay 1 / 3 | 1 / 3 | 1 / 1 | |
| extra gap 10 / 50 | 0 / 0 | 1 / 1 | only because G_max is given to the algorithm |
| strong (jitter 2, speed 3 %, delay 3, gap 50) | none | 2 | best case tau = 20: 5.5 false alarms per 1000 |

Without tolerance (tau = 0) every algorithm that uses timers produces false alarms in nearly every healthy product as soon as jitter or delay is present (910-1000 per 1000 products); B1 has none in any configuration because edge order is never disturbed by these noise types.

## 5. What the paper may and may not claim
- May: in a simulated three-sensor conveyor, a sensor-local watchdog (B0) isolates stuck-ON faults better than the sequence rule and the full timer rule, and needs a tolerance larger than the timing noise to avoid false alarms; the sensitivity of tau to jitter, speed variation and delay is quantified.
- May not: claim a new algorithm; claim PLC-level validation of any noise result; claim "realistic" noise without physical sources (D-S1-2, edit 4); claim "pre-registered" without an external deposit (edit 3); claim priority without the S7 literature search.
- Must state: the start-up transient; the known-G_max assumption; that FA_max, the tau grid, the noise ranges and the realistic setting are the assistant's delegated choices, fixed in writing before the noise runs; that a McNemar p value of about 1e-249 only says the effect is large in a simulation with a deterministic fault logic.

## 6. Process log (honest)
- Ideal-model Group A analyses were run before section 12 was committed (they are post hoc).
- The first noise run was aborted after 5 configurations because of a swapped return order in the McNemar helper (it labelled B0 as "worse" with zero noise). Fixed with a unit test; no rule, seed or size was changed.
- Commit order in git = order of work. GitHub receives all commits at the upload time, so there is no external time-stamp yet.

```
`docs\decisions_log.md`:

```md
# decisions_log.md

Last updated: 2026-12-08.

Purpose: every expert decision, with its date, status, and reason. A decision is fixed before the results it governs are seen. A later change needs a new dated entry. Do not edit an agreed entry to match results.

Status values:
- AGREED: the user agreed in writing or in the conversation.
- DELEGATED: the user asked the assistant to choose; the choice is recorded here and is fixed.
- DECIDED: a documented rule or procedure.
- RECORDED: a fact about what was done, kept for the record.
- PROPOSAL: suggested, not yet agreed.
- OPEN: needs a decision before the work that depends on it.

Stage status (2026-11-29):
- B1: specification complete, verified in Python (b1_check.py, 8 of 8).
- B2: specification complete, verified in Python (b2_check.py, 8 of 8 first alarms; baseline 0 false alarms).
- Injection-time sweep: complete in Python (methods.py, 120 scenarios; sweep_results.csv written).
- B3: specification agreed (section 6a). Python sweep complete (b3_sweep.py, 120 of 120 detected; baseline none).
- Healthy false-alarm check: complete in Python (false_alarm.py, 50,000 scans; no alarms from B1, B2, or B3).
- P: not started.
- Open decision for the user: D-IMPL-1 (CODESYS build of B1 and B2).
- Remaining OPEN items belong to later stages.

---

## 1. Source review (2026-11-29)

D-src-1: GVL_Counter declares a global diGlobalCycle, and PLC_PRG declares a local diGlobalCycle with the same name. Inside PLC_PRG the local variable takes precedence, so the increment and the injection test use the local one (shown as PLC_PRG.diGlobalCycle in the watch list). The global copy is never written, stays at 0, and has no effect on any result.
Status: DECIDED (keep as is). Removing the global copy is a code change and needs explicit approval. Document in the methods section.

D-src-2: FB_Plant product period is 501 scans. The product leaves on the scan where the position passes 1000 mm, and that scan has no sensor output. The nominal edges (S1 50/100, S2 250/300, S3 450/500) are confirmed from the source.
Status: DECIDED. Use 501 for the product period in all analysis.

D-src-3: FB_Plant does not reference any global variable. All plant timing is local.
Status: RECORDED.

---

## 2. Experiment procedure

D-EXP-1: Every logged run starts with a cold restart (Онлайн → Перезапуск (холодный)) before F5.
Reason: a warm restart re-initializes declared values, and Write Values does not reset the edge detectors or latched timestamps.
Status: AGREED. Restart type confirmed by the user for runs 04, 05, and 07. Run06 session B is not confirmed (see section 10, U-1).

D-EXP-2: Only three declarations change between runs: iFault, iFaultSensor, diInjectCycle. No other code changes during the experiment series.
Status: AGREED.

D-EXP-3: Injection cycle is chosen per run so the fault creates a clean spurious edge:
- Stuck-ON while the real sensor is FALSE creates a rising edge at the injection cycle.
- Stuck-OFF while the real sensor is TRUE creates a falling edge at the injection cycle.
Runs: run04 at 150 (agreed), run05 at 275 (proceeded after user agreement), run06 at 350 (agreed), run07 at 475 (agreed). Run02 at 300 and run03 at 300 were set before this rule was written. Run03 at 300 is a no-artifact case.
Refined 2026-11-29: the artifact depends on the healthy state of the sensor in the scan before injection (R for stuck-ON if that state is FALSE; F for stuck-OFF if it is TRUE). Verified 120 of 120 in the Python sweep.
Status: AGREED per run. The general rule is tested by the sweep (D-PLANT-8).

D-EXP-4: run04a (S2 stuck-ON at 300) was a trial, not agreed in advance. Its injection coincided with the healthy S2 falling edge.
Status: RECORDED as MASKED. Not used as a detection result. Kept as evidence for RQ1.

D-EXP-5: The online-change message (Онлайн-замена выполнена) is recorded as "not visible" when it is not shown. Run04, run05, and run07 were recorded this way. Ctrl+F7 with no code change does nothing, and the status bar shows Программа не изменилась.
Status: RECORDED.

D-EXP-6: All values in the log come from screenshots or the user's direct reading. No value is filled from memory. Missing values are written as "not recorded".
Status: DECIDED.

---

## 3. Plant model and research design

D-PLANT-1: Product period is 501 scans (see D-src-2).
Status: DECIDED.

D-PLANT-2: RQ2 and RQ3 are confounded in the current model. Speed and cycle time enter only through their product (rSpeed_mm_s × rCycleTime_s, the distance per scan). Changing the CODESYS task interval changes nothing, because the model counts logical scans. As built, the model cannot show an effect of scan-cycle time on accuracy or delay.
Status: OPEN. Options for the user:
(a) Add a mechanism that makes scan time matter, such as a sensor sampling delay or timing jitter. This is a code change and needs approval.
(b) Treat RQ3 in the Python mirror with an explicit assumption, and state in the paper that the CODESYS model does not test it.
(c) Another option proposed by the user.
Needed before the RQ3 stage.

D-PLANT-3: bP1Pass is hard-coded for 200 mm/s. It must not be used as a fault detector in speed tests.
Status: DECIDED.

D-PLANT-4: Repetitions. The model is deterministic, so identical runs give identical results. Variation comes from injection cycle, sensor, fault type, speed, and method. Identical runs are not presented as replicates.
Status: PROPOSAL. Awaiting user agreement.

D-PLANT-5: Speed range for the speed tests: 100, 125, 200, and 250 mm/s. Derived values:
- ON duration: 100, 80, 50, 40 scans.
- S1 to S2 gap: 400, 320, 200, 160 scans.
- Nominal S1 rise and fall: 100/200, 80/160, 50/100, 40/80.
Each speed needs its own nominal values, documented before its runs.
Status: OPEN. Needs approval, and a code change to rSpeed_mm_s. Needed before the speed stage.

D-PLANT-6: Threshold policy under speed change. Option A: fixed thresholds from baseline speed, for the main RQ2 test. Option B: scaled thresholds (tau = 400 mm / v), as a clearly labelled secondary experiment.
Status: PROPOSAL. Awaiting user agreement. Needed before the speed stage.

D-PLANT-7: Delayed fault. Proposed range 0 to 99 scans, with a 100-scan shift buffer per sensor. This is a code addition.
Status: OPEN. Needs approval before any build.

D-PLANT-8: Injection-time sweep. Injection cycles 25 to 500 in steps of 25 (20 values), for S1, S2, S3, each stuck-ON and stuck-OFF (120 scenarios), each run for 3000 scans through B1 and B2 in the Python mirror. Six scenarios are checked in CODESYS against the Python results after the B1 and B2 blocks are built (see D-IMPL-1).
Status: AGREED by user (2026-11-29). Sweep run: see section 4 (RECORDED). The six-scenario CODESYS check is pending D-IMPL-1.

D-IMPL-1: Build B1 and B2 in CODESYS as separate function blocks. Each reads only the observed signals (bS1_Obs, bS2_Obs, bS3_Obs), and PLC_PRG is otherwise unchanged. This is a code change.
Status: OPEN. Awaiting an explicit yes or no from the user.

---

## 4. Logging, analysis, and methods mirror

D-LOG-1: The experiment log uses the 22-column format in experiment_log.csv. Column names are the reference for the Python analysis.
Status: DECIDED.

D-LOG-2: A Python mirror of the plant and the methods writes one CSV row per run. CODESYS remains the reference. The mirror must match CODESYS on a sample of runs before bulk results are used.
Status: AGREED by user (2026-11-29). Plant mirror: mirror.py, 63 of 63 PASS against recorded runs. Methods mirror: methods.py, self-test 8 of 8 PASS against recorded first alarms. CODESYS sample check pending D-IMPL-1.

D-LOG-3: Metric definitions. AGREED by user (2026-11-29).
- Detection rate = detected scenarios / all faulty scenarios.
- Isolation accuracy = correct / detected, reported for Rule-E (primary) and Rule-O (secondary). Ambiguous outcomes count as wrong.
- Delay is reported for all detections, and separately for detections with delay above 0. The second is the primary measure, because delay 0 comes from the injection artifact.
- Accuracy on committed answers (answers that are not ambiguous) is reported alongside the headline accuracy.
- False-alarm rate: see the RECORDED result below.

RECORDED (2026-11-29): methods.py sweep results, 120 scenarios, output in methods_output.txt and sweep_results.csv.
- Artifact at injection matches the rule: 120 of 120.
- B1 detected: 120 of 120 (first alarm at injection, delay 0: 38). Rule-E correct among detected: 82 of 120. Rule-O correct: 38 of 120.
- B2 detected: 120 of 120 (first alarm at injection, delay 0: 21). Rule-E correct among detected: 104 of 120. Rule-O correct: 57 of 120.
- Baseline F0 over 3000 scans: B1 alarms 0, B2 alarms 0.
Note: every stuck fault is detected by both methods, so detection alone does not separate them. Differences appear in isolation and delay. The delayed-fault and speed tests are expected to produce misses.

RECORDED (2026-11-29): healthy false-alarm check, false_alarm.py, 50,000 scans (99.8 products), Python mirror.
- B1 alarms: 0. B2 alarms: 0. B3 alarm: none.
- Per-product false-alarm rate: 0 of 99.8. 95% upper bound about 3% (rule of three).
- Caveat: the model has no noise, so this shows no false alarms under ideal timing only. Timing tolerance under real jitter is tested with the speed stage (D-B2-1).

---

## 5. Diagnosis method B1 (sequence-based)

D-B1-1: Rule-E is the primary isolation rule (blame the sensor whose expected edge did not come). Rule-O is secondary, reported for comparison (blame the sensor whose unexpected edge arrived).
Status: AGREED by user (2026-11-29). Fixed before any Python result is seen.

D-B1-2: Edges that occur in the same scan are processed in the order of the expected sequence E = [R1, F1, R2, F2, R3, F3].
Status: DELEGATED to the assistant (2026-11-29) and fixed. Chosen because:
(a) on a healthy plant, E-order is the physical order in which products reach the sensors (upstream first);
(b) it does not depend on how the PLC program is written;
(c) it is the rule already in the B1 specification.
Sensitivity to report: in run02, E-order gives first alarm "expected F2, observed R1" (Rule-E blames S2, wrong). Processing F2 first would give "expected R3, observed R1" (Rule-E blames S3, wrong). Rule-E is wrong either way on run02, so the choice does not change the correctness of Rule-E on this run. Report this in the paper.

D-B1-3: Isolation and detection delay use the first alarm of each run only. All alarms are counted and reported as a secondary measure.
Status: DELEGATED to the assistant (2026-11-29) and fixed. Chosen because:
(a) the first alarm is the first observable symptom of the fault;
(b) later alarms depend on how the sequence resynchronised, so they mix the fault with the method's own recovery;
(c) fixing the rule before results prevents choosing whichever alarm gives the best answer.

B1 verification (2026-11-29): b1_check.py matches the hand predictions on all 8 faulty and baseline runs (8 of 8 PASS).

---

## 6. Diagnosis method B2 (timer-based)

D-B2-1: tol = 0 scans for the main B2 test. Reason: the model is ideal, so a healthy product must match exactly, and any alarm on a healthy run is a true false alarm. Revisit when the speed stage needs a documented tolerance.
Status: AGREED by user (2026-11-29).

D-B2-2: ON_LONG is raised at the start edge + 51 scans. MISSING_R2 and MISSING_R3 are raised at their start edge + 201 scans. Both with tol = 0. Reason: these are the earliest scans at which the timeout proves the timing wrong.
Status: AGREED by user (2026-11-29).

D-B2-3: A new rising edge of a sensor restarts that sensor's ON timer. A new R1 restarts gap timer 12. A new R2 restarts gap timer 23. Alarms already raised are kept. Reason: a new rising edge means a new product has started, so the old timer no longer applies.
Status: AGREED by user (2026-11-29).

D-B2-4: Isolation and detection delay use the first alarm of each run only. All alarms are counted and reported as a secondary measure. Same reasons as D-B1-3.
Status: DELEGATED to the assistant (2026-11-29) and fixed.

D-B2-5: Within a scan, timeouts due at that scan are evaluated first, then the scan's edges are processed in the order of E = [R1, F1, R2, F2, R3, F3], the same as D-B1-2. Each edge checks its timer before restarting the timer it starts. Reason: this makes same-scan ordering deterministic.
Status: DELEGATED to the assistant (2026-11-29) and fixed.

D-B2-6: Gap timer 31 is started by the falling edge of S3 (the end of a product), with a nominal gap of 51 scans and a timeout at 52 scans. It raises GAP31 if R1 arrives out of window, and MISSING_R1 at the timeout. Product 1's first R1 is not checked, because no reference exists before it. Reason: without this timer, B2 cannot detect a missing first-sensor edge at all, so run03 (S1 stuck-OFF) would never raise an alarm.
Status: DELEGATED to the assistant (2026-11-29) and fixed.

D-B2-7: B2 isolation uses Rule-E primary and Rule-O secondary, the same as B1 (D-B1-1). Rule-E is correct on 5 of 7 faulty runs and Rule-O on 6 of 7 (verified in b2_check.py). The rule is not changed because of these results. Both rules are reported, and the paper states the difference and its cause (gap alarms caused by injection artifacts on a neighbouring sensor).
Status: DELEGATED to the assistant (2026-11-29) and fixed.

B2 verification (2026-11-29): b2_check.py matches the hand predictions on all 8 first-alarm rows. Baseline run01b gives 0 false alarms over 3000 scans. Early false alarms from injection artifacts (run04 MISSING_R3 at scan 351, run07 MISSING_R1 at scan 527) are recorded in diagnosis_methods_spec.md, section 11.6. They are excluded from isolation and delay by D-B2-4.

---

## 6a. Diagnosis method B3 (combined)

D-B3-1: B3 raises an alarm only when both B1 and B2 have raised one. Its first alarm is the later of the two first-alarm scans.
Status: AGREED by user (2026-11-29) for the rule (proposal C). The timing rule (later of the two) is DELEGATED to the assistant (2026-11-29) and fixed.

D-B3-2: B3 names a sensor only when B1 and B2 name the same sensor. Otherwise the isolation is "ambiguous", counted as wrong.
Status: AGREED by user (2026-11-29) (proposal C). Fixed before the B3 result was seen.

D-B3-3: Rule-E is primary and Rule-O is secondary, as for B1 and B2.
Status: DELEGATED to the assistant (2026-11-29) and fixed.

RECORDED (2026-11-29): b3_sweep.py output, 120 scenarios, saved as b3_output.txt and b3_results.csv.
- Detected: 120 of 120 (first alarm at injection, delay 0: 6). Matches the prediction.
- Rule-E correct among detected: 70 of 120. Ambiguous (counted as wrong): 46.
- Rule-E committed answers (not ambiguous): 74. Correct among committed: 70 (95%). Wrong among committed: 4.
- Rule-O correct among detected: 32 of 120. Ambiguous (counted as wrong): 88. Committed answers: 32, all correct.
- Baseline F0 over 3000 scans: B3 alarm none.
Note: B3 is more cautious than B1 and B2. It gives fewer answers, and nearly all of its committed answers are correct. The paper reports both the headline accuracy and the accuracy on committed answers, as set in D-LOG-3.

---

## 7. Diagnosis method P (time-gap fingerprint)

Status: NOT STARTED. Needs its own specification and decisions (per-product features, fingerprint table, classification rule, thresholds) before coding. Its main purpose is to test RQ1 and RQ2 against B1, B2, and B3.

---

## 8. Code changes approved

C-1 (2026-11-29): Restore two disabled lines in PLC_PRG implementation: the diGlobalCycle increment and bRun := bStartSystem. Restored to the version that passed P1. Build confirmed with 0 errors.
Status: AGREED by user and DONE.

C-2 (2026-11-29): Declaration value changes for runs 02 to 07, as listed in D-EXP-2.
Status: AGREED and DONE (per run).

No other code change has been approved. D-IMPL-1 (section 3) is pending.

---

## 9. Literature and publication

D-LIT-1: Scope of the literature review (sources and search topics).
Status: OPEN. Needed before the literature stage.

D-JRN-1: Target journal and its submission requirements.
Status: OPEN. Needed before the writing stage.

---

## 10. Records of uncertainty

U-1: Run06 session B: restart type not confirmed by the user. The session's readings match session A, so the result is kept, and the uncertainty is stated in the log notes.
Status: RECORDED.

U-2: Run03 second snapshot (cycle 5104): restart method not recorded. A clean re-run is recommended (see handover v4, section 13).
Status: RECORDED. Optional re-run pending user decision.

U-3: Run02 diCycle at injection was not recorded.
Status: RECORDED.

U-4: Product count after injection was not recorded for runs 02 to 07. The "about 80 products" figure for run04 is an estimate.
Status: RECORDED.
---

## 11. Reproducibility (S0, 2026-12-08)

D-REPRO-1: The reproducibility work (parameter `scans`, tests, Makefile, results.json) is kept on its own commits so that the baseline (tag `v0.9-baseline`) can be compared with every later state.
Status: AGREED (2026-12-08).

D-REPRO-2: All existing numbers of the paper are recomputed from the code into `results/results.json` (`src/export_results.py`). The output is deterministic (two runs are byte-identical). Gate S0 = `pytest` passes, `src/reproduce_paper.py` gives 57 of 57, and `results.json` is unchanged by any later change that is meant to leave the ideal model alone (acceptance test of D-NOISE-1). Retrospective analyses (B0, all-phase sweep, oracle) are labelled POST HOC in the paper.
Status: AGREED (2026-12-08).

D-REPRO-3: `simulate(fault, sensor, inject, scans=None)` takes the run length as a parameter. The earlier practice of overwriting the module constant `methods.SCANS` from `false_alarm.py` is removed. Default behaviour (3000 scans) is unchanged; all stored outputs are reproduced (CSV files differ only in line endings; `results/b2_check_output.txt` carries a stale header, "revision 7", which is not changed).
Status: AGREED (2026-12-08).


---

## 12. S1 pre-specification for the English article (drafted and agreed 2026-12-08)

Rule: Group A entries are POST HOC (the idea and the prototype result were seen in the master plan before the entry was written); the paper must call them exploratory. Group B entries are pre-registered: written before any run of the experiment. Status of this section: AGREED on 2026-12-08, on the author's written instruction to make the whole project ready ("let's go ahead"), with the four edits listed in D-S1-2. The author may veto any entry by a new dated entry; nothing here is externally time-stamped yet (see D-S1-2, edit 3). Honest execution log: the ideal-model analyses of Group A (B0, all-phase sweep, two-period check, oracle) were written and run in the working copy BEFORE this section was committed; they are post hoc anyway. No noise code (Group B) existed and no noise run had been made when this section and protocol/seeds.json were committed.

D-S1-1: Delegated parameter choices. On 2026-12-08 the author asked the assistant to decide the open parameters. Chosen values: (1) FA_max = 1 false alarm per 1000 products, about one per 84 minutes of continuous operation (one product = 501 scans = 5.01 s); (2) sweep range 2..501 with the two-period check (D-SWEEP-2, D-SWEEP-3); (3) speed experiment skipped for now; (4) physical justification of the noise ranges still has to be supplied by the author [AUTHOR ACTION]; (5) no extra comparator (B2 with local-alarm priority) unless the supervisor asks. The author may change any of these before S2 code is written, by a new dated entry.
Status: DELEGATED.

### Group A: post hoc (exploratory)

D-B0-1: Baseline B0 (sensor-local watchdog) raises only the alarms of B2 that involve one sensor: ON_LONG_k, ON_SHORT_k, MISSING_R1, MISSING_R2, MISSING_R3. Definitions, nominal times and tolerance are exactly those of B2 (D-B2-1 to D-B2-5, tol = 0 in the ideal model). B0 is not claimed as a new method; it is B2 without its two-sensor alarms.
Status: AGREED (2026-12-08). POST HOC (first seen in the master plan).

D-B0-2: GAP12, GAP23 and GAP31 are excluded from B0, because each compares two sensors and therefore blames a sensor through an inference, not through that sensor's own signal.
Status: AGREED (2026-12-08). POST HOC.

D-B0-3: B0 uses the first alarm of each run only (as D-B1-3, D-B2-4). Suspect sensor by Rule E (the sensor owning the wrong ON duration or the missing edge). Rule O is not defined for MISSING alarms and is not reported for B0. Detection delay is measured from injection and from first visibility, as in D-LOG-3.
Status: AGREED (2026-12-08). POST HOC.

D-SWEEP-2: Primary grid of the all-phase sweep = every injection scan t_f = 2, 3, …, 501 (500 values; one full product period of 501 scans; 3 sensors × 2 fault levels = 3000 scenarios). t_f = 1 is excluded because edge detection needs a previous scan. The earlier grid 2…500 (1497 scenarios per fault level) and the 20-point grid stay as secondary comparisons. Reason for 501: the earlier grid left out one phase of the period.
Status: AGREED (2026-12-08). POST HOC (the 2…500 sweep was already run; the extension to 501 was suggested by the plan).

D-SWEEP-3: The claim "the system is periodic with period 501, so one period is enough" is NOT assumed. The algorithms have a start-up transient (the first R1 of a run is not checked, D-B2-4; the first alarm may fall in the second product). Therefore a check is registered: repeat the sweep for t_f = 2…1002 (two periods) and report, for each algorithm and fault level, whether the correct/incorrect outcome at t_f and t_f + 501 is the same. Any difference is reported and explained, not removed.
Status: AGREED (2026-12-08). Pre-specified as a check; the result was unknown when it was written.

D-ORACLE-1: The oracle diagnoser (S3) keeps all hypotheses (sensor k, level φ, start time t_f) plus "healthy" that are consistent with the observed signals up to the current scan; the healthy phase is known. It reports t_det (first scan where "healthy" is eliminated) and t_loc (first scan where all surviving faulty hypotheses name the same sensor). Delay is split into a physical part (fault not yet visible, t_vis − t_f) and an algorithmic part (t_alarm − t_vis). In the ideal model the prototype gave t_loc = t_vis in 120/120 scenarios, so this result is POST HOC and is reported as a benchmark, not as a finding. The oracle becomes informative only under timing deviations (see D-ORACLE-2).
Status: AGREED (2026-12-08). POST HOC for the ideal model.

### Group B: pre-registered (before any noise run)

D-NOISE-1: Tolerance τ (scans) is added to B0 and B2; default τ = 0. Definitions: ON_LONG at start + ON_NOM + τ + 1; ON_SHORT if the ON duration is < ON_NOM − τ; a gap alarm (GAP12/23/31) if |elapsed − nominal| > τ; MISSING_R2/R3 at nominal + τ + 1; GAP31 and MISSING_R1 windows are widened by the known maximum extra gap G_max between products. B1 has no timers and is unchanged. **Acceptance test for the code change, fixed now:** with τ = 0 and no noise, results.json must be unchanged (all baseline numbers identical). If it is not, the change is rejected.
Status: AGREED (2026-12-08). Pre-specified (no noise code existed when this was committed).

D-NOISE-2: Noise model and levels (Python mirror only; CODESYS verification covers the ideal model). Primary experiment: τ ∈ {0, 1, 2, 3, 5, 8, 12, 20} × edge jitter σ_j ∈ {0, 0.5, 1, 2, 4} scans (40 cells). Secondary, one factor at a time with τ = 0 and τ = best primary value: speed variation σ_v ∈ {0, 1 %, 3 %}; sensor delay d_k ∈ {0, 1, 3} scans; random extra gap G ∈ {0, 10, 50} scans. Three combined settings: *weak* (σ_j 0.5, σ_v 0, d 0, G 0), *realistic* (σ_j 1, σ_v 1 %, d 1, G 10), *strong* (σ_j 2, σ_v 3 %, d 3, G 50). **Dropped:** the "scan time T" factor — by D-PLANT-2 it enters only through v·T and duplicates the speed experiment. One scan = 10 ms = 2 mm at 200 mm/s, so σ_j = 1 scan = 10 ms. The physical justification of these ranges (sensor datasheets, PLC input-filter times) must be supplied and cited by the author before the results are interpreted. **[AUTHOR ACTION] [VERIFY]**
Status: AGREED (2026-12-08). Pre-specified (no noise code existed when this was committed).

D-NOISE-3: Protocol. Healthy runs: ≥ 10 000 products per configuration; false alarms reported per 1000 products with a Wilson 95 % interval. Faulty runs: ≥ 500 per (sensor × level × configuration), t_f uniform over the product period; random seeds fixed in a file committed before the runs (base seed 20261208, one seed per configuration index). Paired comparisons between algorithms on identical runs: exact McNemar test. Delay: median with bootstrap 95 % interval (10 000 resamples). With 40 cells, only the headline claim of D-NOISE-4 is tested formally; the rest are reported as estimates with intervals, not filtered by p-values.
Status: AGREED (2026-12-08). Pre-specified (no noise code existed when this was committed).

D-NOISE-4: Decision rule for the story (set before any noise result exists). FA_max, the largest acceptable false-alarm rate, is set to 1 per 1000 products (value chosen by the assistant on delegation, see D-S1-1; the author may veto it before S2 code is written) (≈ one false alarm per 84 minutes of continuous operation, since one product = 501 scans = 5.01 s). "B0 dominates in a cell" means: its false-alarm rate ≤ FA_max, its stuck-ON isolation accuracy ≥ 99 %, and it is not worse than B1 or B2 on stuck-ON isolation (McNemar). Branch 1 (Part D tree): B0 dominates in the *realistic* setting for at least one τ. Branch 2 (trade-off): in the *realistic* setting no τ gives FA ≤ FA_max with isolation ≥ 99 %, or B2/B1 beat B0. Branch 3 (mixed): anything else. The branch is chosen by this rule, then discussed with the supervisor in S5; the rule is not changed after the results.
Status: AGREED (2026-12-08). Pre-specified (no noise code existed when this was committed). FA_max is DELEGATED (D-S1-1).

D-NOISE-5: Closes the open noise/plant decisions: D-PLANT-2 → resolved by dropping the T factor (D-NOISE-2). D-PLANT-7 (delayed fault) → replaced by the sensor-delay factor d_k, no change to the CODESYS plant. D-PLANT-5 and D-PLANT-6 (speed tests) → NOT in the primary study; skipped for now (delegated choice, D-S1-1); may be reopened later with a new entry if time permits.
Status: AGREED (2026-12-08).

D-SCOPE-1: Claims policy. (1) No claim of a new diagnostic algorithm. (2) No claim of "PLC-level" validation unless the algorithms run in CODESYS and the hold-out check of S6 is done; otherwise the paper is a *simulation study*. (3) Group A analyses are labelled exploratory in the text. (4) No priority claim ("for the first time") without the extended, documented literature search of S7.
Status: AGREED (2026-12-08).



### Added on 2026-12-08 before any noise code (implementation details and the four edits)

D-S1-2: Four edits to the S1 proposal, accepted together with the agreement of this section. (1) The false-alarm criterion of D-NOISE-4 uses the UPPER end of the Wilson 95 % interval, not the point estimate (D-NOISE-7). (2) Thresholds are chosen on separate TUNING runs and confirmed on fresh TEST runs with different seeds (D-NOISE-7, protocol/seeds.json). (3) "Pre-registered" is NOT claimed in the paper unless the text of this section is deposited externally (for example on OSF) before the results are made public; until then the paper says "pre-specified in the project repository before the noise experiments were run" and gives the commit. The author must push the commit that contains this section, and should deposit this section on OSF [AUTHOR ACTION]. (4) The physical basis of the noise ranges (D-NOISE-2) is NOT yet supplied: until the author supplies and cites it, the paper must call the ranges illustrative and uncalibrated, and must not call any setting "realistic" without that qualification [AUTHOR ACTION] [VERIFY].
Status: AGREED (2026-12-08).

D-NOISE-6: Implementation details of the noise model, fixed before any noise run. Python mirror only (D-NOISE-2).
(a) Plant. Product i has speed multiplier v_i = max(0.5, 1 + sigma_v * Z) (Z standard normal; v_i = 1 when sigma_v = 0). Its position after d scans is 2 * v_i * d mm. Sensor k is ON for the scans d with p_k <= 2 * v_i * d < p_k + 100 (p = 100, 500, 900 mm). The product is on the belt for d = 1 .. floor(1000 / (2 * v_i)), followed by one reset scan (all sensors OFF), then by an extra gap of g_i ~ uniform integer on 0..G scans (all sensors OFF), then the next product starts. With v = 1 and G = 0 this is exactly the mirror (period 501).
(b) Edge jitter. Every rise and every fall of every sensor window is moved by an independent integer round(sigma_j * Z) scans. If the moved fall is not later than the moved rise, the window is set to one scan.
(c) Sensor delay. Sensor k has a fixed delay delta_k, drawn once per run, uniform on the integers 0..d (d = level of the factor; independent for the three sensors; the same for its rises and falls).
(d) Fault injection as in the ideal model: from scan t_f on the observed signal of the faulty sensor is constant (stuck-ON = TRUE, stuck-OFF = FALSE). Edges are taken from the observed signals; the edge memory starts FALSE.
(e) Faulty run. The injection scan is t_f = 1002 + u with u uniform on 0..500 (third nominal product slot, so that the start-up transient D-SWEEP-3 is over). The run ends at the first alarm of the algorithm or at scan t_f + 1503, whichever comes first. The first alarm of the run is used (D-B1-3, D-B2-4, D-B0-3). An alarm before t_f counts as a first alarm of the run (it is a false alarm that also spoils isolation).
(f) Healthy run: 10 000 products as in (a), no fault.
(g) Algorithms with tolerance (D-NOISE-1). B1 is unchanged. B2 and B0 use tau and G_max (= G of the configuration, known to the algorithm): ON_LONG at start + 50 + tau + 1; ON_SHORT if the ON duration < 50 - tau; GAP12 and GAP23 if |elapsed - 200| > tau; MISSING_R2 and MISSING_R3 at 200 + tau + 1 after the previous rise; GAP31 if elapsed < 51 - tau or elapsed > 51 + tau + G_max; MISSING_R1 at 51 + tau + G_max + 1 after F3. Each algorithm is implemented twice (a scan-by-scan reference and a fast event-driven version) and the tests require identical alarms.
(h) Metrics. False-alarm rate = number of healthy product slots in which at least one alarm is raised, divided by the number of products, reported per 1000 products with the Wilson 95 % interval. Isolation accuracy (per algorithm, per fault level) = fraction of ALL faulty runs of that level in which the first alarm of the run names the true sensor by Rule E (B3 is not part of the noise study); no alarm in the window counts as not correct. Detection rate = fraction with a first alarm at or after t_f. Delay = first alarm scan - t_f over runs with a first alarm at or after t_f; median with a bootstrap 95 % interval (D-NOISE-3).
(i) Configurations and their order are in protocol/seeds.json. The tolerance grid is tau in {0, 1, 2, 3, 5, 8, 12, 20}; every configuration is evaluated for every tau on the SAME generated runs (paired). "Weak" is configuration 1, "realistic" is configuration 11, "strong" is configuration 12. The primary 40-cell experiment of D-NOISE-2 is configurations 0..4 (sigma_j in 0, 0.5, 1, 2, 4) x the tau grid.
Status: AGREED (2026-12-08). Pre-specified.

D-NOISE-7: Tuning, test and the exact decision rule (amends D-NOISE-4 and D-NOISE-3). Each configuration is generated twice with different seeds (protocol/seeds.json): TUNING runs (10 000 healthy products; 500 faulty runs per sensor and level) and TEST runs (10 000 healthy products; 1000 faulty runs per sensor and level). Criterion FA-OK for an algorithm at a given tau: the upper end of the Wilson 95 % interval of its false-alarm rate is <= FA_max = 1 per 1000 products. Choice of tau on the tuning runs only, in the realistic setting: tau_0 = the smallest tau for which B0 is FA-OK and has stuck-ON isolation accuracy >= 99 %; tau_2 = the smallest tau for which B2 is FA-OK (if none, the tau with the lowest false-alarm rate). B1 has no tau. B0 DOMINATES in the realistic setting if, on the TEST runs at tau_0: B0 is FA-OK, B0's stuck-ON isolation accuracy is >= 99 %, and B0 is not significantly worse than B1 and than B2 at tau_2 on stuck-ON isolation (exact McNemar test on the paired test runs; "significantly worse" = more discordant pairs against B0 and two-sided p < 0.05). Branch 1: B0 dominates. Branch 2: no tau_0 exists on the tuning runs, or B0 fails a condition on the test runs, or B1 or B2 is significantly better than B0. Branch 3: anything else. Everything else (all other cells) is reported as estimates with intervals and is not tested. The rule is not changed after the results.
Status: AGREED (2026-12-08). Pre-specified.

D-ORACLE-2: The oracle diagnoser is NOT run under timing noise in this version of the study. Reason: it needs a hypothesis space that includes the noise parameters, which is a separate piece of work. The oracle is reported only as an ideal-model benchmark (D-ORACLE-1). May be reopened by a new entry.
Status: AGREED (2026-12-08).

D-HOLD-1: Not written and not done: no hold-out check of the Python results in CODESYS (S6) is made in this version. By D-SCOPE-1 (2) the paper is therefore a simulation study and must not claim PLC-level validation of B0, of the tolerances or of any noise result.
Status: AGREED (2026-12-08).

D-NOISE-8: Clarification of the branch rule of D-NOISE-7 (written before any noise run; the text of D-NOISE-7 does not make the three branches exhaustive and distinct). Branch 1 = B0 dominates (all conditions of D-NOISE-7 hold on the TEST runs). Branch 2 = no tau_0 exists on the TUNING runs in the realistic setting, OR B1 or B2 is significantly better than B0 on stuck-ON isolation on the test runs. Branch 3 = tau_0 exists and B0 is not significantly worse than B1 and B2, but B0 fails the false-alarm condition or the 99 % isolation condition on the TEST runs (tuning not confirmed). Test of "significantly worse" and "significantly better": exact two-sided McNemar test, p < 0.05, on the paired stuck-ON test runs, comparing B0 at tau_0 with B1 and with B2 at tau_2. Ties and test results with p >= 0.05 count as "not significantly different". A pre-fault alarm (alarm before t_f) makes the run "not correct" (D-NOISE-6 e, h).
Status: AGREED (2026-12-08). Pre-specified.

```
`docs\diagnosis_methods_spec.md`:

```md
# diagnosis_methods_spec.md

Revision 8. Changes from revision 6: section 11 (B2) verified in Python (b2_check.py, 2026-11-29). First-alarm results match the hand predictions in all 8 runs. Baseline run01b gives 0 false alarms over 3000 scans. Later and early artifact-driven alarms are documented in section 11.8. B1 sections (1 to 10) are unchanged.
## B1: Sequence-based diagnosis
Status: Specification verified in Python mirror. Not yet implemented or tested in CODESYS. No CODESYS code until approved.

### 1. Inputs
- bS1_Obs, bS2_Obs, bS3_Obs (observed signals only).
- Rising (R) and falling (F) edges detected on each observed signal, as in PLC_PRG.
- B1 uses no time values and no cycle counters. Only the order of edges matters.

### 2. Expected healthy sequence per product
E = [R1, F1, R2, F2, R3, F3]
(S1 rise, S1 fall, S2 rise, S2 fall, S3 rise, S3 fall)
Index: E[0] = R1, E[1] = F1, E[2] = R2, E[3] = F2, E[4] = R3, E[5] = F3.

### 3. State
- k = index of the next expected edge, 0 to 5.
- Start at k = 0.

### 4. Per-scan rule
- Collect all edges that occur in the same scan.
- Process them in the order of E (so R1 before F2, and so on). [D-B1-2]
- For each edge e:
  - If e == E[k]: k = k + 1. If k == 6, the product is complete: k = 0.
  - If e != E[k]: record an alarm, set k = 0, then compare the same edge e once more with E[0].
    If it matches, k = 1. If it does not match, drop e.
    Edges in the same scan that are processed after this step are handled in the normal way.
    They may raise further alarms. Only the first alarm of a run is used for isolation and delay. [D-B1-3]

### 5. Alarm record
Each alarm stores: scan number, expected edge E[k], observed edge e,
suspect under Rule-E, suspect under Rule-O.

### 6. Isolation rules (both pre-registered, both reported)
- Rule-E (primary, agreed 2026-11-29): suspect the sensor of the expected edge E[k].
  Reason: a missing edge is the first visible symptom of a stuck sensor.
- Rule-O (secondary, comparison): suspect the sensor of the unexpected edge e.

### 7. Detection and delay
- Detected: at least one alarm during the run.
- Detection delay = first alarm scan - injection cycle.
- Baseline (F0): any alarm is a false alarm.

### 8. Known limits (to state in the paper)
- Time-blind: cannot detect a timing fault (for example, delayed S2 that keeps the order).
- A fault can pass silently for one product if its artifact edge happens to match E[k]
  (run05 is an example).
- Isolation depends on which edge is the first mismatch, so the two rules can disagree.
- Artifact-first detection: in run02 the first alarm occurs on the injection scan itself, so its
  delay is 0 by construction. Report such cases separately from detections that come from later edges.
- Baseline false-alarm evidence so far: one run of 3000 scans (about six products). A stable
  false-alarm rate needs many more healthy products, which belongs to the bulk-run stage.

### 9. Decisions
- D-B1-1: Rule-E primary, Rule-O secondary. AGREED by user (2026-11-29).
- D-B1-2: Same-scan edges processed in the order of E. DELEGATED to assistant, fixed (2026-11-29).
- D-B1-3: Isolation and delay use the first alarm of each run only. DELEGATED to assistant, fixed (2026-11-29).
Full reasons are in decisions_log.md, section 5.

### 10. Predicted and verified outputs on recorded runs
Status: VERIFIED in Python mirror (b1_check.py, 8 of 8 PASS, 2026-11-29). The rows below are the Python results.
Not yet tested in CODESYS.

Assumptions: product 1 starts at scan 0 after a cold restart (consistent with run04, where iRise2 = 150 at injection 150). Product p starts at (p - 1) x 501 scans, so product p's R1 is at 50 + (p - 1) x 501.

| Run | Fault | Injection | First alarm (scan) | Expected | Observed | Rule-E suspect | Rule-O suspect | True fault | Delay |
|---|---|---|---|---|---|---|---|---|---|
| run01b | none | - | none | - | - | - | - | F0 | - |
| run02 | S1 stuck-ON | 300 | 300 | F2 | R1 | S2 (wrong) | S1 (right) | S1 stuck-ON | 0 |
| run03 | S1 stuck-OFF | 300 | 751 | R1 | R2 | S1 (right) | S2 (wrong) | S1 stuck-OFF | 451 |
| run04a | S2 stuck-ON | 300 | 450 | F2 | R3 | S2 (right) | S3 (wrong) | S2 stuck-ON | 150 |
| run04 | S2 stuck-ON | 150 | 450 | F2 | R3 | S2 (right) | S3 (wrong) | S2 stuck-ON | 300 |
| run05 | S2 stuck-OFF | 275 | 951 | R2 | R3 | S2 (right) | S3 (wrong) | S2 stuck-OFF | 676 |
| run06 | S3 stuck-ON | 350 | 551 | F3 | R1 | S3 (right) | S1 (wrong) | S3 stuck-ON | 201 |
| run07 | S3 stuck-OFF | 475 | 1052 | R3 | R1 | S3 (right) | S1 (wrong) | S3 stuck-OFF | 577 |

Summary:
- Rule-E is correct for 6 of 7 faulty runs (all except run02).
- Rule-O is correct for 1 of 7 (run02).
- Run02: at cycle 300 the artifact R1 and the healthy F2 occur in the same scan. Before that scan the sequence has processed R2 at 250 and is waiting for F2 (k = 3). R1 is processed first and is the first mismatch, so the first alarm is expected F2, observed R1. F2 is then processed after the re-sync and may raise a second alarm, which is not used.
- Run03: the first alarm is in product 2 at 751, when R2 arrives while the sequence waits for R1. Product 1 completes normally, because its S1 edges occur before the injection.
- Run04a: the healthy S2 fall at 300 is masked. The first alarm is at 450, when R3 arrives while the sequence waits for F2.
- Run04: the artifact R2 at 150 matches E[2], so the first alarm is at 450 (the sequence waits for F2 and gets R3).
- Run05: the artifact F2 at 275 matches E[3], so product 1 passes silently. The first alarm is at 951, when R3 arrives while the sequence waits for R2.
- Run06: the artifact R3 at 350 matches E[4], so the first alarm is in product 2 at 551, when R1 arrives while the sequence waits for F3.
- Run07: the artifact F3 at 475 matches E[5], so product 1 completes. The first alarm is in product 3 at 1052, when R1 arrives while the sequence waits for R3.

Next step (after approval): implement B1 in CODESYS as a test block and run it on the same recorded scenarios. Compare with the table above before any further use.

---

## 11. B2: Timer-based diagnosis
Status: VERIFIED in Python mirror (b2_check.py, 2026-11-29, revision 8). The first-alarm predictions in 11.8 match all 8 runs. Baseline run01b gives 0 false alarms over 3000 scans. Not yet implemented or tested in CODESYS. No CODESYS code until approved. Decisions D-B2-1 to D-B2-7 are fixed.

### 11.1 Inputs
- bS1_Obs, bS2_Obs, bS3_Obs (observed signals only).
- Rising (R) and falling (F) edges on each observed signal, with the scan number of each edge.
- Nominal values from the healthy plant (FB_Plant, verified in the source review):
  - ON duration: 50 scans.
  - R1 to R2 gap and R2 to R3 gap: 200 scans each.
  - F3 to next R1 gap: 51 scans (501 - 500 + 50, from the 501-scan product period).
- B2 uses no state from B1 and does not use the sequence E. It uses the product period only through the F3 to R1 gap.

### 11.2 Parameters (fixed)
- tol = 0 scans (D-B2-1). The model is ideal, so a healthy product must match exactly.
- ON_NOM = 50, GAP_NOM = 200, GAP31_NOM = 51.
- Timeout offsets: ON_LONG at start + 51; MISSING_R2 and MISSING_R3 at start + 201; MISSING_R1 at F3 + 52 (D-B2-2, D-B2-6).

### 11.3 Timers and rules
Every timer restarts on its own start edge (D-B2-3).

- ON timer for sensor s: started by R_s.
  - At F_s: if the duration (scan of F_s - scan of R_s) is less than 50, raise ON_SHORT_s at that scan. A duration of exactly 50 is healthy. The timer is then off.
  - Timeout: if no F_s has arrived when the scan equals R_s + 51, raise ON_LONG_s at that scan. The timer is then off.
- Gap timer 12: started by R1.
  - At R2: if the elapsed time is not exactly 200, raise GAP12 at that scan. The timer is then off.
  - Timeout: if no R2 has arrived when the scan equals R1 + 201, raise MISSING_R2. The timer is then off.
- Gap timer 23: started by R2.
  - At R3: if the elapsed time is not exactly 200, raise GAP23 at that scan. The timer is then off.
  - Timeout: if no R3 has arrived when the scan equals R2 + 201, raise MISSING_R3. The timer is then off.
- Gap timer 31: started by F3 (the end of each product).
  - At R1: if the elapsed time is not exactly 51, raise GAP31 at that scan. The timer is then off.
  - Timeout: if no R1 has arrived when the scan equals F3 + 52, raise MISSING_R1. The timer is then off.
  - This timer is not active before the first F3, so product 1's first R1 is not checked (D-B2-6).
- Order within a scan (D-B2-5):
  1. Evaluate all timeouts due at this scan (ON_LONG, MISSING_R2, MISSING_R3, MISSING_R1).
  2. Process this scan's edges in the order of E = [R1, F1, R2, F2, R3, F3].
  3. For each edge, check the timer for that edge first, then restart the timer that the edge starts.
- Only the first alarm of a run is used for isolation and delay (D-B2-4).

### 11.4 Isolation rules (pre-registered, both reported; Rule-E primary, D-B2-7)

| Alarm | Rule-E (primary): suspect | Rule-O (secondary): suspect |
|---|---|---|
| ON_LONG_s, ON_SHORT_s | s (the sensor whose duration was wrong) | s (the same sensor) |
| GAP12 (R2 out of window) | 1 (the sensor that started the timer) | 2 (the sensor whose edge arrived out of window) |
| GAP23 (R3 out of window) | 2 (the sensor that started the timer) | 3 (the sensor whose edge arrived out of window) |
| GAP31 (R1 out of window) | 3 (the sensor that started the timer, via its falling edge) | 1 (the sensor whose edge arrived out of window) |
| MISSING_R2 | 2 (the sensor whose expected edge did not come) | none (no edge arrived) |
| MISSING_R3 | 3 (the sensor whose expected edge did not come) | none |
| MISSING_R1 | 1 (the sensor whose expected edge did not come) | none |

Note: for gap alarms, an early or late edge can be caused by an injection artifact on the other sensor, not by the sensor Rule-E names. The paper must state this, because the two rules disagree on gap alarms by design.

### 11.5 Detection and delay
- Detected: at least one alarm during the run.
- Detection delay = first alarm scan - injection cycle. Same definition as B1 (section 7).
- Baseline (F0): any alarm is a false alarm.

### 11.6 Known limits (to state in the paper)
- Blind to order: B2 does not check that the sensors fire in sequence. A swapped order with the right timing would pass.
- Timing-only: a fault that keeps the timing of every edge within the window is not detected.
- Dependence on tol: with tol = 0 an ideal plant is exact, but any real jitter would cause false alarms. The speed stage needs a documented tol (revisit D-B2-1).
- Artifact timing: an injection artifact starts a timer as if it were a real edge. This can make the first alarm occur at the injection itself or shortly after.
- Early false alarms from artifacts: an artifact can start a gap timer whose healthy edge is still about 100 scans away, so a later alarm is false even though the fault is real. Observed in the Python check:
  - run04: MISSING_R3 at scan 351. The artifact R2 at 150 started gap timer 23. The healthy R3 of product 1 would arrive at 450.
  - run07: MISSING_R1 at scan 527. The artifact F3 at 475 started gap timer 31. The healthy R1 of product 2 would arrive at 551.
  These alarms are excluded from isolation and delay by D-B2-4, but any count of all alarms includes them. The paper must report both counts.
- Product 1 is not checked for a missing first R1 (D-B2-6).
- Timers only start on edges. A fault that removes a sensor's edges for a whole product is detected only through the F3 to R1 reference.

### 11.7 Decisions for B2
- D-B2-1: tol = 0 scans. AGREED by user (2026-11-29).
- D-B2-2: ON_LONG at start + 51; MISSING_R2 and MISSING_R3 at start + 201; both with tol = 0. AGREED by user (2026-11-29).
- D-B2-3: a new rising edge restarts that sensor's ON timer. A new R1 restarts gap timer 12. A new R2 restarts gap timer 23. Alarms already raised are kept. AGREED by user (2026-11-29).
- D-B2-4: isolation and detection delay use the first alarm of each run only. DELEGATED to assistant, fixed (2026-11-29).
- D-B2-5: timeouts first, then the scan's edges in E-order. DELEGATED to assistant, fixed (2026-11-29).
- D-B2-6: gap timer 31 (F3 to R1, nominal 51, timeout 52), with the MISSING_R1 and GAP31 alarms. DELEGATED to assistant, fixed (2026-11-29).
- D-B2-7: B2 isolation uses Rule-E primary and Rule-O secondary, as for B1 (D-B1-1). DELEGATED to assistant, fixed (2026-11-29).

### 11.8 Verified first-alarm results (b2_check.py, 2026-11-29)

| Run | First alarm | Scan | Delay | Rule-E | Rule-O | Matches hand prediction |
|---|---|---|---|---|---|---|
| run01b | none | - | - | - | - | yes |
| run02 | ON_LONG (S1) | 351 | 51 | S1 (right) | S1 (right) | yes |
| run03 | MISSING_R1 | 552 | 252 | S1 (right) | none | yes |
| run04a | ON_LONG (S2) | 301 | 1 | S2 (right) | S2 (right) | yes |
| run04 | GAP12 | 150 | 0 | S1 (wrong) | S2 (right) | yes |
| run05 | ON_SHORT (S2) | 275 | 0 | S2 (right) | S2 (right) | yes |
| run06 | GAP23 | 350 | 0 | S2 (wrong) | S3 (right) | yes |
| run07 | ON_SHORT (S3) | 475 | 0 | S3 (right) | S3 (right) | yes |

Summary:
- Rule-E is correct on 5 of 7 faulty runs (run02, run03, run04a, run05, run07).
- Rule-O is correct on 6 of 7 faulty runs (run02, run04a, run04, run05, run06, run07). Run03 has no Rule-O suspect.
- Run02's worked example (ON_LONG at 351, delay 51) is confirmed.

Later alarms (recorded, not used for isolation or delay, per D-B2-4):
- run02: MISSING_R2 at 501 (artifact R1 at 300 started gap timer 12). MISSING_R1 at 552 (stuck-ON hides product 2's R1, which would arrive at 551).
- run03: MISSING_R1 at 552, 1053 and 1554, one per product (stuck-OFF hides every S1 rise after injection).
- run04a: MISSING_R2 at 752 and 1253 (stuck-ON hides the R2 of products 2 and 3).
- run04: ON_LONG (S2) at 201 (artifact R2 at 150 started the ON timer; stuck-ON holds S2 high). MISSING_R3 at 351 (early false alarm, see 11.6).
- run05: MISSING_R2 at 752 and 1253 (stuck-OFF hides the R2 of products 2 and 3).
- run06: ON_LONG (S3) at 401 (artifact R3 at 350 started the ON timer). MISSING_R3 at 952 (hides the R3 of product 2).
- run07: MISSING_R1 at 527 (early false alarm, see 11.6). MISSING_R3 at 952 (hides the R3 of product 2).

Next step: implement B2 in CODESYS only after approval, and run the same recorded scenarios to compare with this table.
```
`plc\FB_Plant.st`:

```st
// FB_Plant (second block of test_code.txt)
FUNCTION_BLOCK FB_Plant
VAR_INPUT
    bRun : BOOL;
    rSpeed_mm_s : LREAL := 200.0;
    rCycleTime_s : LREAL := 0.01;
END_VAR
VAR_OUTPUT
    bS1_True : BOOL;
    bS2_True : BOOL;
    bS3_True : BOOL;
    rPosition_mm : LREAL;
    diCycle : DINT;
END_VAR
VAR
    rProductLength_mm : LREAL := 100.0;
    rConveyorLength_mm : LREAL := 1000.0;
    rS1_Pos : LREAL := 100.0;
    rS2_Pos : LREAL := 500.0;
    rS3_Pos : LREAL := 900.0;
    rEps : LREAL := 0.000001;
    bProductActive : BOOL := FALSE;
END_VAR

IF bRun AND NOT bProductActive THEN
    bProductActive := TRUE;
    diCycle := 0;
    rPosition_mm := 0.0;
END_IF;

IF bRun AND bProductActive THEN
    diCycle := diCycle + 1;
    rPosition_mm := DINT_TO_LREAL(diCycle) * rSpeed_mm_s * rCycleTime_s;
    IF rPosition_mm > rConveyorLength_mm + rEps THEN
        bProductActive := FALSE;
        diCycle := 0;
        rPosition_mm := 0.0;
    END_IF;
END_IF;

bS1_True := bProductActive AND (rPosition_mm >= rS1_Pos - rEps) AND (rPosition_mm < rS1_Pos + rProductLength_mm - rEps);
bS2_True := bProductActive AND (rPosition_mm >= rS2_Pos - rEps) AND (rPosition_mm < rS2_Pos + rProductLength_mm - rEps);
bS3_True := bProductActive AND (rPosition_mm >= rS3_Pos - rEps) AND (rPosition_mm < rS3_Pos + rProductLength_mm - rEps);
END_FUNCTION_BLOCK

```
`plc\GVL_Counter.st`:

```st
VAR_GLOBAL
    diGlobalCycle : DINT := 0;
END_VAR
```
`plc\PLC_PRG.st`:

```st
PROGRAM PLC_PRG
VAR
	bS1_Obs : BOOL;
    bS2_Obs : BOOL;
    bS3_Obs : BOOL;
    iFault : INT := 2;        // 0 = none, 1 = stuck-ON, 2 = stuck-OFF
    iFaultSensor : INT := 3;    // 1, 2 or 3
    diInjectCycle : DINT := 475; // global cycle when the fault starts
    myConveyor : FB_Plant;
    bStartSystem : BOOL := TRUE;
    rtS1 : R_TRIG;
	rtS2 : R_TRIG;
    rtS3 : R_TRIG;
    ftS1 : F_TRIG;
    ftS2 : F_TRIG;
    ftS3 : F_TRIG;
    iRise1 : DINT;
    iRise2 : DINT;
    iRise3 : DINT;
    iFall1 : DINT;
    iFall2 : DINT;
    iFall3 : DINT;
    bP1Pass : BOOL;
	diGlobalCycle : DINT := 0;
END_VAR
 	diGlobalCycle := diGlobalCycle + 1;
	
	myConveyor(
		bRun := bStartSystem,
		rSpeed_mm_s := 200.0,
		rCycleTime_s := 0.01
	);
	
	bS1_Obs := myConveyor.bS1_True;
	bS2_Obs := myConveyor.bS2_True;
	bS3_Obs := myConveyor.bS3_True;
	
	IF (iFault > 0) AND (diGlobalCycle >= diInjectCycle) THEN
		IF iFaultSensor = 1 THEN
			IF iFault = 1 THEN bS1_Obs := TRUE;
			ELSIF iFault = 2 THEN bS1_Obs := FALSE;
			END_IF;
		ELSIF iFaultSensor = 2 THEN
			IF iFault = 1 THEN bS2_Obs := TRUE;
			ELSIF iFault = 2 THEN bS2_Obs := FALSE;
			END_IF;
		ELSIF iFaultSensor = 3 THEN
			IF iFault = 1 THEN bS3_Obs := TRUE;
			ELSIF iFault = 2 THEN bS3_Obs := FALSE;
			END_IF;
		END_IF;
	END_IF;
	
	rtS1(CLK := bS1_Obs);
	rtS2(CLK := bS2_Obs);
	rtS3(CLK := bS3_Obs);
	ftS1(CLK := bS1_Obs);
	ftS2(CLK := bS2_Obs);
	ftS3(CLK := bS3_Obs);
	
	IF rtS1.Q THEN iRise1 := myConveyor.diCycle; END_IF;
	IF rtS2.Q THEN iRise2 := myConveyor.diCycle; END_IF;
	IF rtS3.Q THEN iRise3 := myConveyor.diCycle; END_IF;
	
	IF ftS1.Q THEN iFall1 := myConveyor.diCycle; END_IF;
	IF ftS2.Q THEN iFall2 := myConveyor.diCycle; END_IF;
	IF ftS3.Q THEN iFall3 := myConveyor.diCycle; END_IF;
	
	bP1Pass := (iRise1 = 50) AND (iRise2 = 250) AND (iRise3 = 450)
		   AND (iFall1 = 100) AND (iFall2 = 300) AND (iFall3 = 500);

END_PROGRAM

```
`protocol\seeds.json`:

```json
{
  "note": "Fixed before any noise run (decision D-NOISE-3, D-NOISE-7). Seed of configuration i = base + i. Sub-streams: numpy SeedSequence([seed, stream]) with stream 0 = healthy runs, stream 1..6 = faulty runs of cell (sensor-1)*2 + level (level 1 = stuck-ON, 2 = stuck-OFF).",
  "tuning_base": 20261208,
  "test_base": 30261208,
  "configurations": {
    "0": {"name": "zero", "sigma_j": 0, "sigma_v": 0, "d": 0, "G": 0},
    "1": {"name": "jitter 0.5 (= weak)", "sigma_j": 0.5, "sigma_v": 0, "d": 0, "G": 0},
    "2": {"name": "jitter 1", "sigma_j": 1, "sigma_v": 0, "d": 0, "G": 0},
    "3": {"name": "jitter 2", "sigma_j": 2, "sigma_v": 0, "d": 0, "G": 0},
    "4": {"name": "jitter 4", "sigma_j": 4, "sigma_v": 0, "d": 0, "G": 0},
    "5": {"name": "speed 1 %", "sigma_j": 0, "sigma_v": 0.01, "d": 0, "G": 0},
    "6": {"name": "speed 3 %", "sigma_j": 0, "sigma_v": 0.03, "d": 0, "G": 0},
    "7": {"name": "delay 1", "sigma_j": 0, "sigma_v": 0, "d": 1, "G": 0},
    "8": {"name": "delay 3", "sigma_j": 0, "sigma_v": 0, "d": 3, "G": 0},
    "9": {"name": "gap 10", "sigma_j": 0, "sigma_v": 0, "d": 0, "G": 10},
    "10": {"name": "gap 50", "sigma_j": 0, "sigma_v": 0, "d": 0, "G": 50},
    "11": {"name": "realistic", "sigma_j": 1, "sigma_v": 0.01, "d": 1, "G": 10},
    "12": {"name": "strong", "sigma_j": 2, "sigma_v": 0.03, "d": 3, "G": 50}
  },
  "tau_grid": [0, 1, 2, 3, 5, 8, 12, 20],
  "tuning": {"healthy_products": 10000, "faulty_runs_per_cell": 500},
  "test": {"healthy_products": 10000, "faulty_runs_per_cell": 1000},
  "bootstrap_resamples": 10000,
  "FA_max_per_1000_products": 1.0
}

```
`pytest.ini`:

```ini
[pytest]
testpaths = tests
pythonpath = src
markers =
    slow: tests that take more than a few seconds (deselect with -m "not slow")

```
`requirements-dev.txt`:

```txt
# Development and the S2-S4 experiments (the baseline scripts need only the standard library).
numpy>=1.26
matplotlib>=3.8
pytest>=8

```
`requirements.txt`:

```txt
# No third-party packages are needed.
# All code uses the Python standard library only (tested with Python 3.12).

```
`results\allphase_501.csv`:

```csv
CSV Schema (1 sample row):
Headers: sensor, fault, t_f, t_vis, B0_scan, B0_sensor, B0_correct, B0_delay_inj, B0_delay_vis, B1_scan, B1_sensor, B1_correct, B1_delay_inj, B1_delay_vis, B2_scan, B2_sensor, B2_correct, B2_delay_inj, B2_delay_vis, B3_scan, B3_sensor, B3_correct, B3_delay_inj, B3_delay_vis
Sample: "1", "stuck-ON", "2", "2", "53", "1", "1", "51", "51", "250", "1", "1", "248", "248", "53", "1", "1", "51", "51", "250", "1", "1", "248", "248"
... [2999 more rows omitted]

```
`results\allphase_summary.json`:

```json
{
 "grid": "t_f = 2..501",
 "scans_per_run": 3000,
 "scenarios": 3000,
 "second_period_t_f_503_to_1002": {
  "note": "post hoc: same phases as the primary grid, shifted by one period",
  "scenarios": 3000,
  "summary": {
   "B0": {
    "stuck-OFF": {
     "correct": 1500,
     "delay_from_injection": {
      "max": 452,
      "median": 202.0,
      "min": 0,
      "n": 1500
     },
     "delay_from_visibility": {
      "max": 1,
      "median": 1.0,
      "min": 0,
      "n": 1500
     },
     "detected": 1500,
     "scenarios": 1500
    },
    "stuck-ON": {
     "correct": 1500,
     "delay_from_injection": {
      "max": 51,
      "median": 51.0,
      "min": 1,
      "n": 1500
     },
     "delay_from_visibility": {
      "max": 51,
      "median": 51.0,
      "min": 1,
      "n": 1500
     },
     "detected": 1500,
     "scenarios": 1500
    }
   },
   "B1": {
    "stuck-OFF": {
     "correct": 1500,
     "delay_from_injection": {
      "max": 700,
      "median": 417.0,
      "min": 101,
      "n": 1500
     },
     "delay_from_visibility": {
      "max": 700,
      "median": 200.0,
      "min": 101,
      "n": 1500
     },
     "detected": 1500,
     "scenarios": 1500
    },
    "stuck-ON": {
     "correct": 502,
     "delay_from_injection": {
      "max": 350,
      "median": 0.0,
      "min": 0,
      "n": 1500
     },
     "delay_from_visibility": {
      "max": 350,
      "median": 0.0,
      "min": 0,
      "n": 1500
     },
     "detected": 1500,
     "scenarios": 1500
    }
   },
   "B2": {
    "stuck-OFF": {
     "correct": 1500,
     "delay_from_injection": {
      "max": 452,
      "median": 202.0,
      "min": 0,
      "n": 1500
     },
     "delay_from_visibility": {
      "max": 1,
      "median": 1.0,
      "min": 0,
      "n": 1500
     },
     "detected": 1500,
     "scenarios": 1500
    },
    "stuck-ON": {
     "correct": 1051,
     "delay_from_injection": {
      "max": 51,
      "median": 51.0,
      "min": 0,
      "n": 1500
     },
     "delay_from_visibility": {
      "max": 51,
      "median": 51.0,
      "min": 0,
      "n": 1500
     },
     "detected": 1500,
     "scenarios": 1500
    }
   },
   "B3": {
    "stuck-OFF": {
     "correct": 1500,
     "delay_from_injection": {
      "max": 700,
      "median": 417.0,
      "min": 101,
      "n": 1500
     },
     "delay_from_visibility": {
      "max": 700,
      "median": 200.0,
      "min": 101,
      "n": 1500
     },
     "detected": 1500,
     "scenarios": 1500
    },
    "stuck-ON": {
     "correct": 153,
     "delay_from_injection": {
      "max": 350,
      "median": 51.0,
      "min": 0,
      "n": 1500
     },
     "delay_from_visibility": {
      "max": 350,
      "median": 51.0,
      "min": 0,
      "n": 1500
     },
     "detected": 1500,
     "scenarios": 1500
    }
   }
  }
 },
 "summary": {
  "B0": {
   "stuck-OFF": {
    "correct": 1500,
    "delay_from_injection": {
     "max": 550,
     "median": 218.0,
     "min": 0,
     "n": 1500
    },
    "delay_from_visibility": {
     "max": 502,
     "median": 1.0,
     "min": 0,
     "n": 1500
    },
    "detected": 1500,
    "scenarios": 1500
   },
   "stuck-ON": {
    "correct": 1500,
    "delay_from_injection": {
     "max": 51,
     "median": 51.0,
     "min": 1,
     "n": 1500
    },
    "delay_from_visibility": {
     "max": 51,
     "median": 51.0,
     "min": 1,
     "n": 1500
    },
    "detected": 1500,
    "scenarios": 1500
   }
  },
  "B1": {
   "stuck-OFF": {
    "correct": 1500,
    "delay_from_injection": {
     "max": 700,
     "median": 417.0,
     "min": 101,
     "n": 1500
    },
    "delay_from_visibility": {
     "max": 700,
     "median": 200.0,
     "min": 101,
     "n": 1500
    },
    "detected": 1500,
    "scenarios": 1500
   },
   "stuck-ON": {
    "correct": 502,
    "delay_from_injection": {
     "max": 350,
     "median": 0.0,
     "min": 0,
     "n": 1500
    },
    "delay_from_visibility": {
     "max": 350,
     "median": 0.0,
     "min": 0,
     "n": 1500
    },
    "detected": 1500,
    "scenarios": 1500
   }
  },
  "B2": {
   "stuck-OFF": {
    "correct": 1500,
    "delay_from_injection": {
     "max": 550,
     "median": 218.0,
     "min": 0,
     "n": 1500
    },
    "delay_from_visibility": {
     "max": 502,
     "median": 1.0,
     "min": 0,
     "n": 1500
    },
    "detected": 1500,
    "scenarios": 1500
   },
   "stuck-ON": {
    "correct": 1099,
    "delay_from_injection": {
     "max": 51,
     "median": 51.0,
     "min": 0,
     "n": 1500
    },
    "delay_from_visibility": {
     "max": 51,
     "median": 51.0,
     "min": 0,
     "n": 1500
    },
    "detected": 1500,
    "scenarios": 1500
   }
  },
  "B3": {
   "stuck-OFF": {
    "correct": 1500,
    "delay_from_injection": {
     "max": 700,
     "median": 433.0,
     "min": 101,
     "n": 1500
    },
    "delay_from_visibility": {
     "max": 700,
     "median": 200.0,
     "min": 101,
     "n": 1500
    },
    "detected": 1500,
    "scenarios": 1500
   },
   "stuck-ON": {
    "correct": 201,
    "delay_from_injection": {
     "max": 350,
     "median": 51.0,
     "min": 0,
     "n": 1500
    },
    "delay_from_visibility": {
     "max": 350,
     "median": 51.0,
     "min": 0,
     "n": 1500
    },
    "detected": 1500,
    "scenarios": 1500
   }
  }
 },
 "two_period_check": {
  "B0": {
   "stuck-OFF": {
    "delay_differs": 49,
    "detection_differs": 0,
    "outcome_differs": 0,
    "pairs": 1500
   },
   "stuck-ON": {
    "delay_differs": 0,
    "detection_differs": 0,
    "outcome_differs": 0,
    "pairs": 1500
   }
  },
  "B1": {
   "stuck-OFF": {
    "delay_differs": 0,
    "detection_differs": 0,
    "outcome_differs": 0,
    "pairs": 1500
   },
   "stuck-ON": {
    "delay_differs": 0,
    "detection_differs": 0,
    "outcome_differs": 0,
    "pairs": 1500
   }
  },
  "B2": {
   "stuck-OFF": {
    "delay_differs": 49,
    "detection_differs": 0,
    "outcome_differs": 0,
    "pairs": 1500
   },
   "stuck-ON": {
    "delay_differs": 48,
    "detection_differs": 0,
    "outcome_differs": 48,
    "pairs": 1500
   }
  },
  "B3": {
   "stuck-OFF": {
    "delay_differs": 49,
    "detection_differs": 0,
    "outcome_differs": 0,
    "pairs": 1500
   },
   "stuck-ON": {
    "delay_differs": 0,
    "detection_differs": 0,
    "outcome_differs": 48,
    "pairs": 1500
   }
  }
 },
 "two_period_differences_listed_in": "two_period_check.csv (absent if there are none)"
}

```
`results\b1_check_output.txt`:

```txt
B1 first-alarm check against the predictions in spec section 10
======================================================================
PASS  run01b   first alarm scan None   (predicted None  ) delay None
PASS  run02    first alarm scan 300    (predicted 300   ) delay 0
        expected ('F', 2)  observed ('R', 1)  Rule-E S2  Rule-O S1
PASS  run03    first alarm scan 751    (predicted 751   ) delay 451
        expected ('R', 1)  observed ('R', 2)  Rule-E S1  Rule-O S2
PASS  run04a   first alarm scan 450    (predicted 450   ) delay 150
        expected ('F', 2)  observed ('R', 3)  Rule-E S2  Rule-O S3
PASS  run04    first alarm scan 450    (predicted 450   ) delay 300
        expected ('F', 2)  observed ('R', 3)  Rule-E S2  Rule-O S3
PASS  run05    first alarm scan 951    (predicted 951   ) delay 676
        expected ('R', 2)  observed ('R', 3)  Rule-E S2  Rule-O S3
PASS  run06    first alarm scan 551    (predicted 551   ) delay 201
        expected ('F', 3)  observed ('R', 1)  Rule-E S3  Rule-O S1
PASS  run07    first alarm scan 1052   (predicted 1052  ) delay 577
        expected ('R', 3)  observed ('R', 1)  Rule-E S3  Rule-O S1
======================================================================
Runs checked: 8, failures: 0

```
`results\b2_check_output.txt`:

```txt
B2 timer-based check (spec section 11, revision 7), tol = 0
==========================================================================
run01b  fault 0, sensor S1, injection 0
   no alarms
run02  fault 1, sensor S1, injection 300
   FIRST scan 351   ON_LONG     Rule-E S1  Rule-O S1    delay 51
   later scan 501   MISSING_R2  Rule-E S2  Rule-O none  delay 201
   later scan 552   MISSING_R1  Rule-E S1  Rule-O none  delay 252
run03  fault 2, sensor S1, injection 300
   FIRST scan 552   MISSING_R1  Rule-E S1  Rule-O none  delay 252
   later scan 1053  MISSING_R1  Rule-E S1  Rule-O none  delay 753
   later scan 1554  MISSING_R1  Rule-E S1  Rule-O none  delay 1254
run04a  fault 1, sensor S2, injection 300
   FIRST scan 301   ON_LONG     Rule-E S2  Rule-O S2    delay 1
   later scan 752   MISSING_R2  Rule-E S2  Rule-O none  delay 452
   later scan 1253  MISSING_R2  Rule-E S2  Rule-O none  delay 953
run04  fault 1, sensor S2, injection 150
   FIRST scan 150   GAP12       Rule-E S1  Rule-O S2    delay 0
   later scan 201   ON_LONG     Rule-E S2  Rule-O S2    delay 51
   later scan 351   MISSING_R3  Rule-E S3  Rule-O none  delay 201
run05  fault 2, sensor S2, injection 275
   FIRST scan 275   ON_SHORT    Rule-E S2  Rule-O S2    delay 0
   later scan 752   MISSING_R2  Rule-E S2  Rule-O none  delay 477
   later scan 1253  MISSING_R2  Rule-E S2  Rule-O none  delay 978
run06  fault 1, sensor S3, injection 350
   FIRST scan 350   GAP23       Rule-E S2  Rule-O S3    delay 0
   later scan 401   ON_LONG     Rule-E S3  Rule-O S3    delay 51
   later scan 952   MISSING_R3  Rule-E S3  Rule-O none  delay 602
run07  fault 2, sensor S3, injection 475
   FIRST scan 475   ON_SHORT    Rule-E S3  Rule-O S3    delay 0
   later scan 527   MISSING_R1  Rule-E S1  Rule-O none  delay 52
   later scan 952   MISSING_R3  Rule-E S3  Rule-O none  delay 477
==========================================================================
Baseline run01b false alarms over 3000 scans: 0

```
`results\b3_output.txt`:

```txt
B3 combined diagnosis, 120 scenarios
======================================================================
Detected: 120 of 120   (first alarm at injection, delay 0: 6)
Rule-E correct among detected: 70 of 120   (ambiguous, counted as wrong: 46)
Rule-O correct among detected: 32 of 120   (ambiguous, counted as wrong: 88)
----------------------------------------------------------------------
Baseline F0 over 3000 scans: B3 alarm none
======================================================================
Written: b3_results.csv (121 rows: 1 baseline + 120 scenarios)

```
`results\b3_results.csv`:

```csv
CSV Schema (1 sample row):
Headers: run_id, sensor, fault, injection, b3_detected, b3_first_scan, b3_delay, b3_ruleE, b3_ruleO, b3_ruleE_correct, b3_ruleO_correct
Sample: "baseline_F0", "0", "none", "0", "False", "", "", "", "", "False", "False"
... [120 more rows omitted]

```
`results\experiment_log.csv`:

```csv
CSV Schema (1 sample row):
Headers: run_id, date, time, working_file, settings_iFault, settings_iFaultSensor, settings_diInjectCycle, speed_mm_s, cycle_time_s, diGlobalCycle_snapshot, diCycle_snapshot, observed_signal_behaviour, iRise1, iFall1, iRise2, iFall2, iRise3, iFall3, bP1Pass, result, screenshot_file, notes
Sample: "run01", "2026-11-28", "earlier", "not recorded (earlier session)", "0", "1", "0", "200", "0.01", "not recorded", "not recorded", "bS1_Obs equals bS1_True during products", "50", "100", "not recorded", "not recorded", "not recorded", "not recorded", "TRUE", "PASS", "not saved", "pilot; first baseline; file and screenshot not recorded; repeated cleanly as run01b"
... [8 more rows omitted]

```
`results\extra_snapshot_checks_output.txt`:

```txt
Extra CODESYS snapshots: recorded fields only
============================================================
run03 scan 5104 (stuck-OFF S1 @300)
   PASS  obs S1   recorded False  mirror False
   PASS  true S1  recorded True   mirror True
run04 scan 39499 (stuck-ON S2 @150)
   PASS  obs S2   recorded True   mirror True
   PASS  true S2  recorded False  mirror False
============================================================
Checks: 4, failures: 0

```
`results\false_alarm_output.txt`:

```txt
Healthy false-alarm check, 50,000 scans
============================================================
Products (50,000 / 501): 99.8
B1 alarms: 0   first: none
B2 alarms: 0   first: none
B3 alarm raised: no
============================================================

```
`results\methods_output.txt`:

```txt
Step 1. Self-test: this code reproduces the verified first alarms
============================================================================
PASS  run01b   B1 first None   (expected None  ) B2 first None   (expected None  )
PASS  run02    B1 first 300    (expected 300   ) B2 first 351    (expected 351   )
PASS  run03    B1 first 751    (expected 751   ) B2 first 552    (expected 552   )
PASS  run04a   B1 first 450    (expected 450   ) B2 first 301    (expected 301   )
PASS  run04    B1 first 450    (expected 450   ) B2 first 150    (expected 150   )
PASS  run05    B1 first 951    (expected 951   ) B2 first 275    (expected 275   )
PASS  run06    B1 first 551    (expected 551   ) B2 first 350    (expected 350   )
PASS  run07    B1 first 1052   (expected 1052  ) B2 first 475    (expected 475   )
============================================================================
Self-test failures: 0

Step 2. Sweep: 120 scenarios through B1 and B2
============================================================================
Scenarios: 120   (3 sensors x 2 faults x 20 injection cycles)
Artifact at injection matches the rule: 120 of 120

B1  detected: 120 of 120   (first alarm at injection, delay 0: 38)
    Rule-E correct among detected: 82 of 120
    Rule-O correct among detected: 38 of 120

B2  detected: 120 of 120   (first alarm at injection, delay 0: 21)
    Rule-E correct among detected: 104 of 120
    Rule-O correct among detected: 57 of 120

Baseline F0 over 3000 scans: B1 alarms 0, B2 alarms 0
============================================================================
Written: sweep_results.csv (121 rows: 1 baseline + 120 scenarios)

```
`results\mirror_check_output.txt`:

```txt
Mirror check against recorded CODESYS results
============================================================
run01b  baseline, cold restart, scan 5602
   PASS  diCycle    expected 91     mirror 91
   PASS  bP1Pass    expected True   mirror True
   PASS  obs S1     expected True   mirror True
   PASS  true S1    expected True   mirror True
   PASS  iRise1     expected 50     mirror 50
   PASS  iRise2     expected 250    mirror 250
   PASS  iRise3     expected 450    mirror 450
   PASS  iFall1     expected 100    mirror 100
   PASS  iFall2     expected 300    mirror 300
   PASS  iFall3     expected 500    mirror 500
run02  S1 stuck-ON @300, scan 3647
   PASS  obs S1     expected True   mirror True
   PASS  iRise1     expected 300    mirror 300
   PASS  iFall1     expected 100    mirror 100
run03  S1 stuck-OFF @300, scan 3595
   PASS  diCycle    expected 88     mirror 88
   PASS  obs S1     expected False  mirror False
   PASS  true S1    expected True   mirror True
   PASS  iRise1     expected 50     mirror 50
   PASS  iFall1     expected 100    mirror 100
run04a S2 stuck-ON @300 (MASKED), scan 395
   PASS  diCycle    expected 395    mirror 395
   PASS  obs S2     expected True   mirror True
   PASS  true S2    expected False  mirror False
   PASS  iRise2     expected 250    mirror 250
   PASS  iRise3     expected 0      mirror 0
   PASS  iFall2     expected 0      mirror 0
   PASS  iFall3     expected 0      mirror 0
run04  S2 stuck-ON @150, scan 1805
   PASS  obs S2     expected True   mirror True
   PASS  true S2    expected False  mirror False
   PASS  iRise2     expected 150    mirror 150
   PASS  iRise3     expected 450    mirror 450
   PASS  iFall2     expected 0      mirror 0
run04  S2 stuck-ON @150, scan 40357
   PASS  obs S2     expected True   mirror True
   PASS  true S2    expected True   mirror True
   PASS  iRise2     expected 150    mirror 150
   PASS  iFall2     expected 0      mirror 0
run05  S2 stuck-OFF @275, scan 284
   PASS  diCycle    expected 284    mirror 284
   PASS  obs S2     expected False  mirror False
   PASS  true S2    expected True   mirror True
   PASS  iRise2     expected 250    mirror 250
   PASS  iFall2     expected 275    mirror 275
run05  S2 stuck-OFF @275, scan 6273
   PASS  obs S2     expected False  mirror False
   PASS  true S2    expected True   mirror True
   PASS  iRise2     expected 250    mirror 250
   PASS  iRise3     expected 450    mirror 450
   PASS  iFall2     expected 275    mirror 275
run06  S3 stuck-ON @350, scan 567
   PASS  diCycle    expected 66     mirror 66
   PASS  obs S3     expected True   mirror True
   PASS  true S3    expected False  mirror False
   PASS  iRise3     expected 350    mirror 350
   PASS  iFall3     expected 0      mirror 0
run06  S3 stuck-ON @350, scan 5069
   PASS  obs S3     expected True   mirror True
   PASS  true S3    expected False  mirror False
   PASS  iRise3     expected 350    mirror 350
   PASS  iFall3     expected 0      mirror 0
run07  S3 stuck-OFF @475, scan 5177
   PASS  obs S3     expected False  mirror False
   PASS  true S3    expected False  mirror False
   PASS  iRise3     expected 450    mirror 450
   PASS  iRise2     expected 250    mirror 250
   PASS  iFall3     expected 475    mirror 475
   PASS  iFall2     expected 300    mirror 300
run07  S3 stuck-OFF @475, scan 8482
   PASS  obs S3     expected False  mirror False
   PASS  true S3    expected True   mirror True
   PASS  iRise3     expected 450    mirror 450
   PASS  iFall3     expected 475    mirror 475
============================================================
Checks: 63, failures: 0

```
`results\noise_decision.json`:

```json
{
 "FA_max_per_1000_products": 1.0,
 "decision": {
  "branch": 1,
  "config": 11,
  "mcnemar_stuck_ON": {
   "B1": {
    "b0_correct_other_wrong": 2014,
    "b0_significantly_better": true,
    "b0_significantly_worse": false,
    "other_correct_b0_wrong": 0,
    "p": 0.0
   },
   "B2": {
    "b0_correct_other_wrong": 825,
    "b0_significantly_better": true,
    "b0_significantly_worse": false,
    "other_correct_b0_wrong": 0,
    "p": 8.938889586303419e-249
   }
  },
  "name": "realistic",
  "reason": "B0 dominates in this setting",
  "tau_0_from_tuning": 12,
  "tau_2_from_tuning": 12,
  "test_B0_false_alarms_per_1000": 0.0,
  "test_B0_false_alarms_wilson_hi_per_1000": 0.38399837673212994,
  "test_B0_stuck_ON_isolation": 1.0
 },
 "quick_run": false,
 "setting": "realistic (configuration 11)"
}

```
`results\noise_faulty.csv`:

```csv
CSV Schema (1 sample row):
Headers: set, config, name, algo, tau, level, runs, detected, prefault_alarms, correct, correct_rate, correct_wilson_lo, correct_wilson_hi, delay_median, delay_ci_lo, delay_ci_hi
Sample: "tuning", "0", "zero", "B0", "0", "stuck-ON", "1500", "1500", "0", "1500", "1.0", "0.9974455692396235", "1.0", "51.0", "nan", "nan"
... [883 more rows omitted]

```
`results\noise_healthy.csv`:

```csv
CSV Schema (1 sample row):
Headers: set, config, name, algo, tau, products, alarm_products, total_alarms, fa_per_1000, wilson_lo_per_1000, wilson_hi_per_1000
Sample: "tuning", "0", "zero", "B1", "", "10000", "0", "0", "0.0", "0.0", "0.38399837673212994"
... [441 more rows omitted]

```
`results\noise_tau_selection.csv`:

```csv
CSV Schema (1 sample row):
Headers: tau_0_from_tuning, tau_2_from_tuning, test_B0_false_alarms_per_1000, test_B0_false_alarms_wilson_hi_per_1000, test_B0_stuck_ON_isolation, branch, reason, config, name
Sample: "0", "0", "0.0", "0.38399837673212994", "1.0", "1", "B0 dominates in this setting", "0", "zero"
... [12 more rows omitted]

```
`results\oracle_501.csv`:

```csv
CSV Schema (1 sample row):
Headers: sensor, fault, t_f, t_det, t_loc, t_loc_minus_t_det
Sample: "1", "stuck-ON", "2", "2", "2", "0"
... [2999 more rows omitted]

```
`results\oracle_summary.json`:

```json
{
 "algorithm_alarm_minus_t_loc": {
  "B0": {
   "stuck-OFF": {
    "alarm_at_t_loc": 147,
    "alarm_before_t_loc": 0,
    "max": 502,
    "median_t_alarm_minus_t_loc": 1.0,
    "min": 0,
    "n": 1500
   },
   "stuck-ON": {
    "alarm_at_t_loc": 0,
    "alarm_before_t_loc": 0,
    "max": 51,
    "median_t_alarm_minus_t_loc": 51.0,
    "min": 1,
    "n": 1500
   }
  },
  "B1": {
   "stuck-OFF": {
    "alarm_at_t_loc": 0,
    "alarm_before_t_loc": 0,
    "max": 700,
    "median_t_alarm_minus_t_loc": 200.0,
    "min": 101,
    "n": 1500
   },
   "stuck-ON": {
    "alarm_at_t_loc": 998,
    "alarm_before_t_loc": 0,
    "max": 350,
    "median_t_alarm_minus_t_loc": 0.0,
    "min": 0,
    "n": 1500
   }
  },
  "B2": {
   "stuck-OFF": {
    "alarm_at_t_loc": 147,
    "alarm_before_t_loc": 0,
    "max": 502,
    "median_t_alarm_minus_t_loc": 1.0,
    "min": 0,
    "n": 1500
   },
   "stuck-ON": {
    "alarm_at_t_loc": 403,
    "alarm_before_t_loc": 0,
    "max": 51,
    "median_t_alarm_minus_t_loc": 51.0,
    "min": 0,
    "n": 1500
   }
  },
  "B3": {
   "stuck-OFF": {
    "alarm_at_t_loc": 0,
    "alarm_before_t_loc": 0,
    "max": 700,
    "median_t_alarm_minus_t_loc": 200.0,
    "min": 101,
    "n": 1500
   },
   "stuck-ON": {
    "alarm_at_t_loc": 102,
    "alarm_before_t_loc": 0,
    "max": 350,
    "median_t_alarm_minus_t_loc": 51.0,
    "min": 0,
    "n": 1500
   }
  }
 },
 "horizon_scans": 1503,
 "hypotheses": 3001,
 "not_localised_within_horizon": 0,
 "physical_delay_t_vis_minus_t_f": {
  "stuck-OFF": {
   "max": 451,
   "median": 201.0,
   "min": 0
  },
  "stuck-ON": {
   "max": 50,
   "median": 0.0,
   "min": 0
  }
 },
 "scenarios": 3000,
 "t_det_differs_from_t_vis": 0,
 "t_loc_minus_t_det": {
  "equal_zero": 2998,
  "max": 0,
  "min": -200
 }
}

```
`results\recorded_logs\b1_check_output_recorded.txt`:

```txt

C:\Users\User\Desktop\plc_project\conveyor_research\expirements>python b1_check.py
B1 first-alarm check against the predictions in spec section 10
======================================================================
PASS  run01b   first alarm scan None   (predicted None  ) delay None
PASS  run02    first alarm scan 300    (predicted 300   ) delay 0
        expected ('F', 2)  observed ('R', 1)  Rule-E S2  Rule-O S1
PASS  run03    first alarm scan 751    (predicted 751   ) delay 451
        expected ('R', 1)  observed ('R', 2)  Rule-E S1  Rule-O S2
PASS  run04a   first alarm scan 450    (predicted 450   ) delay 150
        expected ('F', 2)  observed ('R', 3)  Rule-E S2  Rule-O S3
PASS  run04    first alarm scan 450    (predicted 450   ) delay 300
        expected ('F', 2)  observed ('R', 3)  Rule-E S2  Rule-O S3
PASS  run05    first alarm scan 951    (predicted 951   ) delay 676
        expected ('R', 2)  observed ('R', 3)  Rule-E S2  Rule-O S3
PASS  run06    first alarm scan 551    (predicted 551   ) delay 201
        expected ('F', 3)  observed ('R', 1)  Rule-E S3  Rule-O S1
PASS  run07    first alarm scan 1052   (predicted 1052  ) delay 577
        expected ('R', 3)  observed ('R', 1)  Rule-E S3  Rule-O S1
======================================================================
Runs checked: 8, failures: 0

```
`results\recorded_logs\b3_output_recorded.txt`:

```txt
B3 combined diagnosis, 120 scenarios
======================================================================
Detected: 120 of 120   (first alarm at injection, delay 0: 6)
Rule-E correct among detected: 70 of 120   (ambiguous, counted as wrong: 46)
Rule-O correct among detected: 32 of 120   (ambiguous, counted as wrong: 88)
----------------------------------------------------------------------
Baseline F0 over 3000 scans: B3 alarm none
======================================================================
Written: b3_results.csv (121 rows: 1 baseline + 120 scenarios)

```
`results\reproduce_paper_output.txt`:

```txt
Reproducing the paper's results (main grid, 120 scenarios)
================================================================================================
Table 2. Detection and localization
  PASS  B1 detected                                                code 120            paper 120
  PASS  B2 detected                                                code 120            paper 120
  PASS  B3 detected                                                code 120            paper 120
  PASS  B1 first alarm at injection (delay 0)                      code 38             paper 38
  PASS  B2 first alarm at injection (delay 0)                      code 21             paper 21
  PASS  B3 first alarm at injection (delay 0)                      code 6              paper 6
  PASS  B1 rule E correct, total                                   code 82             paper 82
  PASS  B1 rule E correct, stuck-ON                                code 22             paper 22
  PASS  B1 rule E correct, stuck-OFF                               code 60             paper 60
  PASS  B2 rule E correct, total                                   code 104            paper 104
  PASS  B2 rule E correct, stuck-ON                                code 44             paper 44
  PASS  B2 rule E correct, stuck-OFF                               code 60             paper 60
  PASS  B3 rule E correct, total                                   code 70             paper 70
  PASS  B3 rule E answers issued                                   code 74             paper 74
  PASS  B3 rule E ambiguous                                        code 46             paper 46
  PASS  B3 rule E correct, stuck-ON (of 14 issued)                 code 10             paper 10
  PASS  B3 rule E issued, stuck-ON                                 code 14             paper 14
  PASS  B1 rule O correct, total                                   code 38             paper 38
  PASS  B1 rule O issued                                           code 120            paper 120
  PASS  B2 rule O correct, total                                   code 57             paper 57
  PASS  B2 rule O issued                                           code 63             paper 63
  PASS  B3 rule O correct, total                                   code 32             paper 32
  PASS  B3 rule O issued                                           code 32             paper 32

Section 6.4. Combined rule and overlap of B1 and B2
  PASS  both B1 and B2 correct                                     code 70             paper 70
  PASS  only B1 correct                                            code 12             paper 12
  PASS  only B2 correct                                            code 34             paper 34
  PASS  neither correct                                            code 4              paper 4
  PASS  B1 and B2 first alarms on different scans                  code 114            paper 114
  PASS  B1 and B2 name different sensors                           code 46             paper 46
  PASS     ... of which stuck-ON                                   code 46             paper 46
  PASS  B3 first alarm later than B2                               code 80             paper 80
  PASS  B3 first alarm later than B1                               code 34             paper 34
  PASS  B3 wrong committed answers                                 code 4              paper 4

Table 3. Detection delay (scans), main grid
  PASS  B1 ON: delay>0 n, median, range, delay0                    code (22, 200.0, (51, 350), 38) paper (22, 200.0, (51, 350), 38)
  PASS  B1 OFF: delay>0 n, median, range, delay0                   code (60, 401.0, (101, 676), 0) paper (60, 401.0, (101, 676), 0)
  PASS  B2 ON: delay>0 n, median, range, delay0                    code (42, 51.0, (1, 51), 18) paper (42, 51.0, (1, 51), 18)
  PASS  B2 OFF: delay>0 n, median, range, delay0                   code (57, 251, (1, 527), 3) paper (57, 251.0, (1, 527), 3)
  PASS  B3 ON: delay>0 n, median, range, delay0                    code (54, 51.0, (25, 350), 6) paper (54, 51.0, (25, 350), 6)
  PASS  B3 OFF: delay>0 n, median, range, delay0                   code (60, 425.5, (101, 676), 0) paper (60, 425.5, (101, 676), 0)

Section 6.3. Delay measured from first visibility, main grid
  PASS  B1 ON: visibility median, range                            code (0.0, (0, 350)) paper (0.0, (0, 350))
  PASS  B2 ON: visibility median, range                            code (50.0, (0, 51)) paper (50.0, (0, 51))
  PASS  B1 OFF: visibility median, range                           code (200.0, (101, 676)) paper (200.0, (101, 676))
  PASS  B2 OFF: visibility median, range                           code (1.0, (0, 502)) paper (1.0, (0, 502))

Section 6.5 and Table 5. Sensitivity to the injection grid (post hoc)
  PASS  shifted grid n=120: B1 rule E correct                      code 80             paper 80
  PASS  shifted grid: B2 rule E correct                            code 104            paper 104
  PASS  shifted grid: B3 rule E correct / issued                   code (68, 72)       paper (68, 72)
  PASS  every moment n=2994: B1 rule E correct                     code 1998           paper 1998
  PASS  every moment: B2 rule E correct                            code 2594           paper 2594
  PASS  every moment: B3 rule E correct / issued                   code (1698, 1798)   paper (1698, 1798)
  PASS  every moment, stuck-ON: B1 correct of 1497                 code 501            paper 501
  PASS  every moment, stuck-ON: B2 correct of 1497                 code 1097           paper 1097
  PASS  every moment, stuck-ON: B3 correct of 1497                 code 201            paper 201
  PASS  every moment, stuck-OFF: B1 correct of 1497                code 1497           paper 1497
  PASS  every moment, stuck-OFF: B2 correct of 1497                code 1497           paper 1497
  PASS  every moment, stuck-OFF: B3 correct of 1497                code 1497           paper 1497

Section 5.1 and 5.3. Artifacts and healthy runs
  PASS  scenarios with an artifact at injection                    code 60             paper 60
  PASS  healthy 3000 scans: B1 + B2 alarms                         code 0              paper 0
================================================================================================
Checks: 57   PASS: 57   FAIL: 0

```
`results\results.json`:

```json
{
 "every_moment_2_to_500": {
  "correct_by_fault": {
   "stuck-OFF": {
    "B1": 1497,
    "B2": 1497,
    "B3": 1497,
    "scenarios": 1497
   },
   "stuck-ON": {
    "B1": 501,
    "B2": 1097,
    "B3": 201,
    "scenarios": 1497
   }
  },
  "scenarios": 2994,
  "summary": {
   "B1": {
    "detected": 2994,
    "ruleE": 1998,
    "ruleE_off": 1497,
    "ruleE_on": 501,
    "ruleO": 996,
    "ruleO_issued": 2994,
    "zero_delay": 996
   },
   "B2": {
    "detected": 2994,
    "ruleE": 2594,
    "ruleE_off": 1497,
    "ruleE_on": 1097,
    "ruleO": 1542,
    "ruleO_issued": 1644,
    "zero_delay": 549
   },
   "B3": {
    "ambiguous": 1196,
    "detected": 2994,
    "ruleE": 1698,
    "ruleE_correct_all": 1698,
    "ruleE_issued": 1798,
    "ruleE_on_correct": 201,
    "ruleE_on_issued": 301,
    "ruleO": 894,
    "ruleO_issued": 894,
    "zero_delay": 102
   }
  }
 },
 "healthy_runs": [
  {
   "B0": 0,
   "B1": 0,
   "B2": 0,
   "scans": 3000
  },
  {
   "B0": 0,
   "B1": 0,
   "B2": 0,
   "scans": 50000
  }
 ],
 "main_grid_120": {
  "correct_by_fault": {
   "stuck-OFF": {
    "B1": 60,
    "B2": 60,
    "B3": 60,
    "scenarios": 60
   },
   "stuck-ON": {
    "B1": 22,
    "B2": 44,
    "B3": 10,
    "scenarios": 60
   }
  },
  "scenarios": 120,
  "summary": {
   "B1": {
    "detected": 120,
    "ruleE": 82,
    "ruleE_off": 60,
    "ruleE_on": 22,
    "ruleO": 38,
    "ruleO_issued": 120,
    "zero_delay": 38
   },
   "B2": {
    "detected": 120,
    "ruleE": 104,
    "ruleE_off": 60,
    "ruleE_on": 44,
    "ruleO": 57,
    "ruleO_issued": 63,
    "zero_delay": 21
   },
   "B3": {
    "ambiguous": 46,
    "detected": 120,
    "ruleE": 70,
    "ruleE_correct_all": 70,
    "ruleE_issued": 74,
    "ruleE_on_correct": 10,
    "ruleE_on_issued": 14,
    "ruleO": 32,
    "ruleO_issued": 32,
    "zero_delay": 6
   }
  }
 },
 "shifted_grid_120": {
  "correct_by_fault": {
   "stuck-OFF": {
    "B1": 60,
    "B2": 60,
    "B3": 60,
    "scenarios": 60
   },
   "stuck-ON": {
    "B1": 20,
    "B2": 44,
    "B3": 8,
    "scenarios": 60
   }
  },
  "scenarios": 120,
  "summary": {
   "B1": {
    "detected": 120,
    "ruleE": 80,
    "ruleE_off": 60,
    "ruleE_on": 20,
    "ruleO": 40,
    "ruleO_issued": 120,
    "zero_delay": 40
   },
   "B2": {
    "detected": 120,
    "ruleE": 104,
    "ruleE_off": 60,
    "ruleE_on": 44,
    "ruleO": 62,
    "ruleO_issued": 66,
    "zero_delay": 22
   },
   "B3": {
    "ambiguous": 48,
    "detected": 120,
    "ruleE": 68,
    "ruleE_correct_all": 68,
    "ruleE_issued": 72,
    "ruleE_on_correct": 8,
    "ruleE_on_issued": 12,
    "ruleO": 36,
    "ruleO_issued": 36,
    "zero_delay": 4
   }
  }
 }
}

```
`results\sweep_results.csv`:

```csv
CSV Schema (1 sample row):
Headers: run_id, sensor, fault, injection, real_state_before_injection, real_state_at_injection, artifact_at_injection, expected_artifact, artifact_matches_expectation, b1_total_alarms, b1_first_scan, b1_first_kind, b1_ruleE, b1_ruleO, b1_delay, b1_ruleE_correct, b1_ruleO_correct, b2_total_alarms, b2_first_scan, b2_first_kind, b2_ruleE, b2_ruleO, b2_delay, b2_ruleE_correct, b2_ruleO_correct
Sample: "baseline_F0", "0", "none", "0", "", "", "", "", "", "0", "", "", "", "", "", "False", "False", "0", "", "", "", "", "", "False", "False"
... [120 more rows omitted]

```
`results\two_period_check.csv`:

```csv
CSV Schema (1 sample row):
Headers: method, sensor, fault, t_f, correct_t, correct_t+501, delay_t, delay_t+501
Sample: "B0", "1", "stuck-OFF", "2", "1", "1", "550", "49"
... [242 more rows omitted]

```
`src\allphase.py`:

```py
"""
allphase.py
All-phase injection sweep, ideal model (decisions D-SWEEP-2 and D-SWEEP-3, docs/decisions_log.md section 12).

Primary grid:   t_f = 2..501  (500 injection scans, one full product period of 501 scans;
                3 sensors x 2 fault levels x 500 = 3000 scenarios).
Two-period check (D-SWEEP-3): t_f = 2..1002. For every t_f in 2..501 the outcome at t_f and at t_f + 501 is compared.
Methods: B0, B1, B2, B3 (first alarm of each run; Rule E names the sensor).
A scenario with no alarm counts as "not correct" for isolation.

Writes results/allphase_501.csv, results/two_period_check.csv, results/allphase_summary.json.
Run from the repository root:  python src/allphase.py
Standard library only (about one minute).
"""

import csv
import json
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mirror import Plant                                   # noqa: E402
from methods import simulate, b1_alarms, b2_alarms, FAULT_NAME   # noqa: E402
from b0 import b0_alarms                                   # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"
PERIOD = 501
GRID_PRIMARY = list(range(2, PERIOD + 1))          # 2..501
GRID_TWO = list(range(2, 2 * PERIOD + 1))          # 2..1002
SCANS = 3000


def healthy_signal(sensor, scans=SCANS):
    p = Plant()
    return {t: p.call()[sensor] for t in range(1, scans + 1)}


_HEALTHY = {s: healthy_signal(s) for s in (1, 2, 3)}


def first_visible(sensor, fault, t_f):
    """t_vis: first scan >= t_f at which the observed signal differs from the healthy one."""
    phi = (fault == 1)
    h = _HEALTHY[sensor]
    for t in range(t_f, SCANS + 1):
        if h[t] != phi:
            return t
    return None


def b3_first(a1, a2):
    if not a1 or not a2:
        return None
    (g1, _, e1, _), (g2, _, e2, _) = a1[0], a2[0]
    return max(g1, g2), (e1 if e1 == e2 else None)


def scenario(sensor, fault, t_f):
    ev = simulate(fault, sensor, t_f)
    a0, a1, a2 = b0_alarms(ev), b1_alarms(ev), b2_alarms(ev)
    t_vis = first_visible(sensor, fault, t_f)
    out = {"sensor": sensor, "fault": FAULT_NAME[fault], "t_f": t_f, "t_vis": t_vis}
    firsts = {"B0": (a0[0][0], a0[0][2]) if a0 else None,
              "B1": (a1[0][0], a1[0][2]) if a1 else None,
              "B2": (a2[0][0], a2[0][2]) if a2 else None,
              "B3": b3_first(a1, a2)}
    for m, r in firsts.items():
        if r is None:
            out.update({f"{m}_scan": "", f"{m}_sensor": "", f"{m}_correct": 0,
                        f"{m}_delay_inj": "", f"{m}_delay_vis": ""})
        else:
            g, e = r
            out.update({f"{m}_scan": g, f"{m}_sensor": "" if e is None else e,
                        f"{m}_correct": int(e == sensor),
                        f"{m}_delay_inj": g - t_f,
                        f"{m}_delay_vis": "" if t_vis is None else g - t_vis})
    return out


def run_grid(grid):
    rows = []
    for sensor in (1, 2, 3):
        for fault in (1, 2):
            for t_f in grid:
                rows.append(scenario(sensor, fault, t_f))
    return rows


def med_range(vals):
    vals = [v for v in vals if v != ""]
    if not vals:
        return None
    return {"n": len(vals), "median": st.median(vals), "min": min(vals), "max": max(vals)}


def summarize(rows):
    out = {}
    for m in ("B0", "B1", "B2", "B3"):
        out[m] = {}
        for fault in ("stuck-ON", "stuck-OFF"):
            sub = [r for r in rows if r["fault"] == fault]
            det = [r for r in sub if r[f"{m}_scan"] != ""]
            out[m][fault] = {
                "scenarios": len(sub),
                "detected": len(det),
                "correct": sum(r[f"{m}_correct"] for r in sub),
                "delay_from_injection": med_range([r[f"{m}_delay_inj"] for r in det]),
                "delay_from_visibility": med_range([r[f"{m}_delay_vis"] for r in det]),
            }
    return out


def two_period_check(rows_two):
    """Compare t_f and t_f + 501 for every t_f in 2..501 (D-SWEEP-3)."""
    idx = {(r["sensor"], r["fault"], r["t_f"]): r for r in rows_two}
    detail, summary = [], {}
    for m in ("B0", "B1", "B2", "B3"):
        summary[m] = {}
        for fault in ("stuck-ON", "stuck-OFF"):
            pairs = diff_correct = diff_detect = diff_delay = 0
            for sensor in (1, 2, 3):
                for t in GRID_PRIMARY:
                    a, b = idx[(sensor, fault, t)], idx[(sensor, fault, t + PERIOD)]
                    pairs += 1
                    same_c = a[f"{m}_correct"] == b[f"{m}_correct"]
                    same_d = (a[f"{m}_scan"] != "") == (b[f"{m}_scan"] != "")
                    da, db = a[f"{m}_delay_inj"], b[f"{m}_delay_inj"]
                    same_t = da == db
                    diff_correct += not same_c
                    diff_detect += not same_d
                    diff_delay += not same_t
                    if not (same_c and same_d and same_t):
                        detail.append({"method": m, "sensor": sensor, "fault": fault, "t_f": t,
                                       "correct_t": a[f"{m}_correct"], "correct_t+501": b[f"{m}_correct"],
                                       "delay_t": da, "delay_t+501": db})
            summary[m][fault] = {"pairs": pairs, "outcome_differs": diff_correct,
                                 "detection_differs": diff_detect, "delay_differs": diff_delay}
    return summary, detail


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    RESULTS.mkdir(exist_ok=True)
    rows_two = run_grid(GRID_TWO)
    rows = [r for r in rows_two if r["t_f"] <= PERIOD]
    write_csv(RESULTS / "allphase_501.csv", rows)
    summary = summarize(rows)
    rows_ss = [r for r in rows_two if r["t_f"] > PERIOD]      # t_f = 502..1002: second period, start-up over
    rows_ss = [r for r in rows_ss if r["t_f"] >= PERIOD + 2]  # 503..1002: the 500 phases 2..501 shifted by one period
    summary_ss = summarize(rows_ss)
    tp_summary, tp_detail = two_period_check(rows_two)
    if tp_detail:
        write_csv(RESULTS / "two_period_check.csv", tp_detail)
    elif (RESULTS / "two_period_check.csv").exists():
        (RESULTS / "two_period_check.csv").unlink()
    doc = {"grid": "t_f = 2..501", "scenarios": len(rows), "scans_per_run": SCANS,
           "summary": summary,
           "second_period_t_f_503_to_1002": {"scenarios": len(rows_ss), "summary": summary_ss,
                                              "note": "post hoc: same phases as the primary grid, shifted by one period"},
           "two_period_check": tp_summary,
           "two_period_differences_listed_in": "two_period_check.csv (absent if there are none)"}
    with open(RESULTS / "allphase_summary.json", "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"All-phase sweep, ideal model: {len(rows)} scenarios (t_f = 2..501)")
    print("=" * 78)
    for m in ("B0", "B1", "B2", "B3"):
        for fault in ("stuck-ON", "stuck-OFF"):
            s = summary[m][fault]
            print(f"{m} {fault:<9} detected {s['detected']:>4}/{s['scenarios']}  "
                  f"correct sensor {s['correct']:>4}/{s['scenarios']}")
    print("-" * 78)
    print("Second period only (t_f = 503..1002, start-up transient over), correct sensor:")
    for m in ("B0", "B1", "B2", "B3"):
        a, b = summary_ss[m]["stuck-ON"], summary_ss[m]["stuck-OFF"]
        print(f"{m}  stuck-ON {a['correct']:>4}/{a['scenarios']}   stuck-OFF {b['correct']:>4}/{b['scenarios']}")
    print("-" * 78)
    print("Two-period check (outcome at t_f vs t_f + 501), number of differing pairs out of 1500 per cell:")
    for m in ("B0", "B1", "B2", "B3"):
        for fault in ("stuck-ON", "stuck-OFF"):
            s = tp_summary[m][fault]
            print(f"{m} {fault:<9} correctness differs {s['outcome_differs']:>4}  "
                  f"detection differs {s['detection_differs']:>4}  delay differs {s['delay_differs']:>4}")
    print("=" * 78)


if __name__ == "__main__":
    main()

```
`src\b0.py`:

```py
"""
b0.py
Baseline B0: sensor-local watchdog (decisions D-B0-1, D-B0-2, D-B0-3 in docs/decisions_log.md, section 12).

B0 raises only the B2 alarms that involve a single sensor: ON_LONG_Sk, ON_SHORT_Sk, MISSING_R1..3.
The two-sensor alarms GAP12, GAP23, GAP31 are left out. B0 is NOT claimed as a new method: it is B2 without
its two-sensor alarms (D-B0-1, D-SCOPE-1).

Alarm tuple format is the same as in methods.py: (scan, text, rule_E, rule_O). Rule O is not defined for
MISSING alarms and is not used for B0 (D-B0-3).
Standard library only.
"""

from methods import b2_alarms

SINGLE_SENSOR_PREFIXES = ("ON_LONG", "ON_SHORT", "MISSING")


def is_single_sensor(text):
    return text.startswith(SINGLE_SENSOR_PREFIXES)


def b0_alarms(events):
    """B0 alarms for an event list from methods.simulate (ideal model, tolerance 0)."""
    return [a for a in b2_alarms(events) if is_single_sensor(a[1])]

```
`src\b1_check.py`:

```py
"""
b1_check.py
Applies the B1 sequence-based rule (decisions_log D-B1-1, D-B1-2, D-B1-3)
to the verified Python mirror and compares the first alarm of each
recorded run with the predictions in diagnosis_methods_spec.md, section 10.
Stage P3 (B1 verification). Needs mirror.py in the same folder.
Run with:  python b1_check.py
"""

from mirror import Plant

# Expected healthy sequence per product (diagnosis_methods_spec.md, section 2).
E = [("R", 1), ("F", 1), ("R", 2), ("F", 2), ("R", 3), ("F", 3)]

SCANS = 3000   # long enough to cover the latest predicted alarm (scan 1052)


def edge_events(fault, sensor, inject, scans):
    """Yields (scan, [edges]) using the same plant and injection as mirror.py."""
    plant = Plant()
    prev = {1: False, 2: False, 3: False}
    for g in range(1, scans + 1):
        healthy = plant.call()
        obs = dict(healthy)
        if fault > 0 and g >= inject:
            obs[sensor] = (fault == 1)
        edges = []
        for s in (1, 2, 3):
            if obs[s] and not prev[s]:
                edges.append(("R", s))
            if prev[s] and not obs[s]:
                edges.append(("F", s))
            prev[s] = obs[s]
        yield g, edges


def b1_first_alarm(events):
    """
    Returns (scan, expected_edge, observed_edge) for the first alarm,
    or None if no alarm occurs. Implements section 4 of the spec.
    """
    k = 0
    for g, edges in events:
        for e in sorted(edges, key=E.index):   # D-B1-2: E-order within a scan
            if e == E[k]:
                k = (k + 1) % 6
            else:
                expected = E[k]
                k = 0
                if e == E[0]:                  # re-sync: compare once more with E[0]
                    k = 1
                return (g, expected, e)        # D-B1-3: first alarm only
    return None


# Predictions from diagnosis_methods_spec.md, section 10 (revision 3).
# Fields: label, fault, sensor, injection, first alarm scan,
#         expected edge, observed edge, Rule-E sensor, Rule-O sensor
PREDICTED = [
    ("run01b", 0, 1, 0,   None, None,    None,    None, None),
    ("run02",  1, 1, 300, 300,  ("F", 2), ("R", 1), 2, 1),
    ("run03",  2, 1, 300, 751,  ("R", 1), ("R", 2), 1, 2),
    ("run04a", 1, 2, 300, 450,  ("F", 2), ("R", 3), 2, 3),
    ("run04",  1, 2, 150, 450,  ("F", 2), ("R", 3), 2, 3),
    ("run05",  2, 2, 275, 951,  ("R", 2), ("R", 3), 2, 3),
    ("run06",  1, 3, 350, 551,  ("F", 3), ("R", 1), 3, 1),
    ("run07",  2, 3, 475, 1052, ("R", 3), ("R", 1), 3, 1),
]


def main():
    print("B1 first-alarm check against the predictions in spec section 10")
    print("=" * 70)
    failures = 0
    for label, fault, sensor, inject, p_scan, p_exp, p_obs, p_rE, p_rO in PREDICTED:
        result = b1_first_alarm(edge_events(fault, sensor, inject, SCANS))
        if result is None:
            got_scan = None
            got_exp = got_obs = got_rE = got_rO = None
        else:
            got_scan, got_exp, got_obs = result
            got_rE = got_exp[1]     # Rule-E: sensor of the expected edge
            got_rO = got_obs[1]     # Rule-O: sensor of the observed edge
        delay = None if got_scan is None or inject == 0 else got_scan - inject
        ok = (got_scan == p_scan and got_exp == p_exp and got_obs == p_obs
              and got_rE == p_rE and got_rO == p_rO)
        if not ok:
            failures += 1
        flag = "PASS" if ok else "FAIL"
        print(f"{flag}  {label:<8} first alarm scan {str(got_scan):<6} "
              f"(predicted {str(p_scan):<6}) delay {str(delay)}")
        if got_scan is not None:
            print(f"        expected {got_exp}  observed {got_obs}  "
                  f"Rule-E S{got_rE}  Rule-O S{got_rO}")
    print("=" * 70)
    print(f"Runs checked: {len(PREDICTED)}, failures: {failures}")


if __name__ == "__main__":
    main()
```
`src\b2_check.py`:

```py
"""
b2_check.py
Timer-based diagnosis B2, as specified in diagnosis_methods_spec.md, section 11 (revision 8).
Runs on the verified mirror (mirror.py) and prints the first alarms of each recorded run,
with the Rule-E and Rule-O suspects. Stage P3 (B2 verification). Standard library only.
Run with:  python b2_check.py
"""

from mirror import Plant

E = [("R", 1), ("F", 1), ("R", 2), ("F", 2), ("R", 3), ("F", 3)]

ON_NOM = 50        # healthy ON duration, scans (tol = 0, D-B2-1)
GAP_NOM = 200      # healthy R1->R2 and R2->R3 gap, scans
GAP31_NOM = 51     # healthy F3->next R1 gap, scans (501 - 500 + 50), D-B2-6
SCANS = 3000


def edges_by_scan(fault, sensor, inject, scans):
    """Same plant and injection as mirror.py. Yields (scan, [edges])."""
    plant = Plant()
    prev = {1: False, 2: False, 3: False}
    for g in range(1, scans + 1):
        healthy = plant.call()
        obs = dict(healthy)
        if fault > 0 and g >= inject:
            obs[sensor] = (fault == 1)
        ed = []
        for s in (1, 2, 3):
            if obs[s] and not prev[s]:
                ed.append(("R", s))
            if prev[s] and not obs[s]:
                ed.append(("F", s))
            prev[s] = obs[s]
        yield g, ed


def b2_alarms(events):
    """
    Returns a list of (scan, kind, rule_E_sensor, rule_O_sensor) in the order raised.
    Implements diagnosis_methods_spec.md, section 11, revision 8.
    """
    alarms = []
    on_start = {1: None, 2: None, 3: None}   # scan of most recent R_s; None = timer off
    gap12 = None                              # started by R1
    gap23 = None                              # started by R2
    gap31 = None                              # started by F3

    for g, ed in events:
        # Step 1: timeouts due at this scan are evaluated first (D-B2-5).
        for s in (1, 2, 3):
            if on_start[s] is not None and g == on_start[s] + ON_NOM + 1:
                alarms.append((g, "ON_LONG", s, s))
                on_start[s] = None
        if gap12 is not None and g == gap12 + GAP_NOM + 1:
            alarms.append((g, "MISSING_R2", 2, None))
            gap12 = None
        if gap23 is not None and g == gap23 + GAP_NOM + 1:
            alarms.append((g, "MISSING_R3", 3, None))
            gap23 = None
        if gap31 is not None and g == gap31 + GAP31_NOM + 1:
            alarms.append((g, "MISSING_R1", 1, None))
            gap31 = None

        # Step 2: this scan's edges, in the order of E (D-B2-5).
        for e in sorted(ed, key=E.index):
            kind, s = e
            if kind == "R":
                if s == 1:
                    if gap31 is not None:
                        if g - gap31 != GAP31_NOM:
                            alarms.append((g, "GAP31", 3, 1))
                        gap31 = None
                    on_start[1] = g
                    gap12 = g
                elif s == 2:
                    if gap12 is not None:
                        if g - gap12 != GAP_NOM:
                            alarms.append((g, "GAP12", 1, 2))
                        gap12 = None
                    on_start[2] = g
                    gap23 = g
                else:  # s == 3
                    if gap23 is not None:
                        if g - gap23 != GAP_NOM:
                            alarms.append((g, "GAP23", 2, 3))
                        gap23 = None
                    on_start[3] = g
            else:  # falling edge
                if on_start[s] is not None:
                    if g - on_start[s] < ON_NOM:
                        alarms.append((g, "ON_SHORT", s, s))
                    on_start[s] = None
                if s == 3:
                    gap31 = g
    return alarms


CHECKS = [
    ("run01b", 0, 1, 0),
    ("run02", 1, 1, 300),
    ("run03", 2, 1, 300),
    ("run04a", 1, 2, 300),
    ("run04", 1, 2, 150),
    ("run05", 2, 2, 275),
    ("run06", 1, 3, 350),
    ("run07", 2, 3, 475),
]


def suspect(s):
    return "none" if s is None else f"S{s}"


def main():
    print("B2 timer-based check (spec section 11, revision 8), tol = 0")
    print("=" * 74)
    baseline_alarms = None
    for label, fault, sensor, inject in CHECKS:
        alarms = b2_alarms(edges_by_scan(fault, sensor, inject, SCANS))
        if label == "run01b":
            baseline_alarms = len(alarms)
        print(f"{label}  fault {fault}, sensor S{sensor}, injection {inject}")
        if not alarms:
            print("   no alarms")
        for idx, (g, kind, e_s, o_s) in enumerate(alarms[:3]):
            tag = "FIRST" if idx == 0 else "later"
            delay = "-" if inject == 0 else str(g - inject)
            print(f"   {tag:<5} scan {g:<5} {kind:<11} "
                  f"Rule-E S{e_s}  Rule-O {suspect(o_s):<4}  delay {delay}")
    print("=" * 74)
    print(f"Baseline run01b false alarms over {SCANS} scans: {baseline_alarms}")


if __name__ == "__main__":
    main()
```
`src\b3_sweep.py`:

```py
"""
b3_sweep.py
Combined diagnosis B3 on the same 120-scenario sweep as methods.py.
Rules (decisions_log section 6a):
  D-B3-1: B3 alarms only when both B1 and B2 alarm. Its first alarm is the later of the two.
  D-B3-2: B3 names a sensor only when B1 and B2 name the same sensor; otherwise "ambiguous".
  D-B3-3: Rule-E primary, Rule-O secondary.
Imports the verified B1 and B2 code from methods.py in the same folder.
Run with:  python b3_sweep.py
"""

import csv
from methods import simulate, b1_alarms, b2_alarms, INJECTIONS, SENSORS, FAULTS, FAULT_NAME

FIELDS = ["run_id", "sensor", "fault", "injection", "b3_detected", "b3_first_scan",
          "b3_delay", "b3_ruleE", "b3_ruleO", "b3_ruleE_correct", "b3_ruleO_correct"]


def b3(ev):
    """Returns (first_scan, ruleE, ruleO), or None if B3 does not alarm."""
    a1 = b1_alarms(ev)
    a2 = b2_alarms(ev)
    if not a1 or not a2:
        return None
    g1, _, e1, o1 = a1[0]
    g2, _, e2, o2 = a2[0]
    first = max(g1, g2)                                   # D-B3-1: later of the two
    rule_e = e1 if e1 == e2 else "ambiguous"              # D-B3-2
    rule_o = o1 if (o2 is not None and o1 == o2) else "ambiguous"
    return first, rule_e, rule_o


def row_for(run_id, sensor, fault_name, inject, res):
    row = {f: "" for f in FIELDS}
    row.update({"run_id": run_id, "sensor": sensor, "fault": fault_name,
                "injection": inject, "b3_detected": res is not None,
                "b3_ruleE_correct": False, "b3_ruleO_correct": False})
    if res is not None:
        first, e, o = res
        row.update({"b3_first_scan": first,
                    "b3_delay": (first - inject) if inject else "",
                    "b3_ruleE": e, "b3_ruleO": o,
                    "b3_ruleE_correct": e == sensor,
                    "b3_ruleO_correct": o == sensor})
    return row


def main():
    rows = []
    for sensor in SENSORS:
        for fault in FAULTS:
            for inject in INJECTIONS:
                ev = simulate(fault, sensor, inject)
                rows.append(row_for(f"S{sensor}_{FAULT_NAME[fault]}_inj{inject}",
                                    sensor, FAULT_NAME[fault], inject, b3(ev)))
    base_res = b3(simulate(0, 1, 0))
    base = row_for("baseline_F0", 0, "none", 0, base_res)

    with open("b3_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerow(base)
        writer.writerows(rows)

    det = [r for r in rows if r["b3_detected"]]
    n = len(rows)
    immediate = sum(1 for r in det if r["b3_delay"] == 0)
    amb_e = sum(1 for r in det if r["b3_ruleE"] == "ambiguous")
    amb_o = sum(1 for r in det if r["b3_ruleO"] == "ambiguous")
    print("B3 combined diagnosis, 120 scenarios")
    print("=" * 70)
    print(f"Detected: {len(det)} of {n}   (first alarm at injection, delay 0: {immediate})")
    print(f"Rule-E correct among detected: {sum(r['b3_ruleE_correct'] for r in det)} of {len(det)}"
          f"   (ambiguous, counted as wrong: {amb_e})")
    print(f"Rule-O correct among detected: {sum(r['b3_ruleO_correct'] for r in det)} of {len(det)}"
          f"   (ambiguous, counted as wrong: {amb_o})")
    print("-" * 70)
    print(f"Baseline F0 over 3000 scans: B3 alarm {'none' if base_res is None else 'RAISED'}")
    print("=" * 70)
    print(f"Written: b3_results.csv ({n + 1} rows: 1 baseline + {n} scenarios)")


if __name__ == "__main__":
    main()
```
`src\export_results.py`:

```py
"""
export_results.py
Writes every baseline number of the paper (main grid, shifted grid, every moment 2..500, healthy runs) from the code
into results/results.json (decision D-REPRO-2). Deterministic: two runs give byte-identical files.
Standard library only. Run from the repository root:  python src/export_results.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from methods import simulate, b1_alarms, b2_alarms                     # noqa: E402
from b0 import b0_alarms                                               # noqa: E402
from reproduce_paper import run_grid, summary, MAIN_GRID, SHIFTED_GRID, ALL_MOMENTS   # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"


def healthy(scans):
    ev = simulate(0, 1, 0, scans=scans)
    return {"scans": scans, "B0": len(b0_alarms(ev)), "B1": len(b1_alarms(ev)), "B2": len(b2_alarms(ev))}


def correct_by_fault(rows):
    out = {}
    for name, fault in (("stuck-ON", 1), ("stuck-OFF", 2)):
        sub = [r for r in rows if r["fault"] == fault]
        out[name] = {"scenarios": len(sub),
                     "B1": sum(1 for r in sub if r["a1"] and r["a1"][0][2] == r["sensor"]),
                     "B2": sum(1 for r in sub if r["a2"] and r["a2"][0][2] == r["sensor"]),
                     "B3": sum(1 for r in sub if r["b3"] and r["b3"]["e"] == r["sensor"])}
    return out


def main():
    RESULTS.mkdir(exist_ok=True)
    doc = {}
    for name, grid in (("main_grid_120", MAIN_GRID), ("shifted_grid_120", SHIFTED_GRID),
                       ("every_moment_2_to_500", ALL_MOMENTS)):
        rows = run_grid(grid)
        doc[name] = {"scenarios": len(rows), "summary": summary(rows, name), "correct_by_fault": correct_by_fault(rows)}
    doc["healthy_runs"] = [healthy(3000), healthy(50000)]
    with open(RESULTS / "results.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, sort_keys=True)
        f.write("\n")
    m = doc["main_grid_120"]["correct_by_fault"]["stuck-ON"]
    print(f"Written: results/results.json (main grid stuck-ON correct: B1 {m['B1']}, B2 {m['B2']}, B3 {m['B3']} of {m['scenarios']})")


if __name__ == "__main__":
    main()

```
`src\extra_snapshot_checks.py`:

```py
"""
extra_snapshot_checks.py

Two CODESYS snapshots are described in the paper (Section 5.1) but were not part of the
12 snapshots in mirror.py. Only some fields were recorded for them in experiment_log.csv:

  run03, scan 5104 (restart method not recorded):  bS1_Obs FALSE, bS1_True TRUE
  run04, scan 39499:                               bS2_Obs TRUE,  bS2_True FALSE

This script checks those recorded fields against the Python mirror and nothing else.
The other values were not recorded, so they cannot be checked here.

Standard library only. Run from the repository root with:
    python src/extra_snapshot_checks.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mirror import run  # noqa: E402

CHECKS = [
    # label, fault, sensor, injection, scan, {field: recorded value}
    ("run03 scan 5104 (stuck-OFF S1 @300)", 2, 1, 300, 5104,
     {"obs": {1: False}, "true": {1: True}}),
    ("run04 scan 39499 (stuck-ON S2 @150)", 1, 2, 150, 39499,
     {"obs": {2: True}, "true": {2: False}}),
]


def main():
    total = failures = 0
    print("Extra CODESYS snapshots: recorded fields only")
    print("=" * 60)
    for label, fault, sensor, inject, scan, exp in CHECKS:
        got = run(fault, sensor, inject, scan, {scan})[scan]
        print(label)
        for s, v in exp["obs"].items():
            total += 1
            ok = got["obs"][s] == v
            failures += not ok
            print(f"   {'PASS' if ok else 'FAIL'}  obs S{s}   recorded {v!s:<6} mirror {got['obs'][s]}")
        for s, v in exp["true"].items():
            total += 1
            ok = got["true"][s] == v
            failures += not ok
            print(f"   {'PASS' if ok else 'FAIL'}  true S{s}  recorded {v!s:<6} mirror {got['true'][s]}")
    print("=" * 60)
    print(f"Checks: {total}, failures: {failures}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

```
`src\false_alarm.py`:

```py
"""
false_alarm.py
Healthy-run false-alarm check, decisions_log D-LOG-3: 50,000 scans (about 100 products).
Uses methods.py (verified). Run with:  python false_alarm.py
"""

from methods import simulate, b1_alarms, b2_alarms

SCANS_HEALTHY = 50000
products = SCANS_HEALTHY / 501

ev = simulate(0, 1, 0, scans=SCANS_HEALTHY)
a1 = b1_alarms(ev)
a2 = b2_alarms(ev)
b3 = bool(a1) and bool(a2)

print("Healthy false-alarm check, 50,000 scans")
print("=" * 60)
print(f"Products (50,000 / 501): {products:.1f}")
print(f"B1 alarms: {len(a1)}   first: {a1[0][0] if a1 else 'none'}")
print(f"B2 alarms: {len(a2)}   first: {a2[0][0] if a2 else 'none'}")
print(f"B3 alarm raised: {'yes' if b3 else 'no'}")
print("=" * 60)
```
`src\methods.py`:

```py
"""
methods.py
Injection-time sweep for diagnosis methods B1 and B2
(decisions_log D-PLANT-8 and D-LOG-2; diagnosis_methods_spec.md sections 4 and 11).
Uses the verified plant mirror (mirror.py) in the same folder.
Step 1: self-test that this code reproduces the verified first alarms.
Step 2: the 120-scenario sweep (sensors 1-3, stuck-ON and stuck-OFF, injection 25 to 500 in steps of 25),
        each run for 3000 scans, through B1 and B2. Writes sweep_results.csv.
Standard library only.
Run with:  python methods.py
"""

import csv
from mirror import Plant

SCANS = 3000
INJECTIONS = list(range(25, 501, 25))     # 20 values
SENSORS = (1, 2, 3)
FAULTS = (1, 2)                           # 1 = stuck-ON, 2 = stuck-OFF
FAULT_NAME = {0: "none", 1: "stuck-ON", 2: "stuck-OFF"}

E = [("R", 1), ("F", 1), ("R", 2), ("F", 2), ("R", 3), ("F", 3)]
ON_NOM, GAP_NOM, GAP31_NOM = 50, 200, 51

# Verified results (diagnosis_methods_spec.md sections 10 and 11.8): label, fault, sensor,
# injection, expected B1 first alarm scan, expected B2 first alarm scan (None = no alarm).
VERIFIED = [
    ("run01b", 0, 1, 0,   None, None),
    ("run02",  1, 1, 300, 300,  351),
    ("run03",  2, 1, 300, 751,  552),
    ("run04a", 1, 2, 300, 450,  301),
    ("run04",  1, 2, 150, 450,  150),
    ("run05",  2, 2, 275, 951,  275),
    ("run06",  1, 3, 350, 551,  350),
    ("run07",  2, 3, 475, 1052, 475),
]


def simulate(fault, sensor, inject, scans=None):
    """Same plant and injection as mirror.py. Returns [(scan, edges, real_state_of_sensor)].
    scans: number of scans to run (default SCANS = 3000). Replaces the old global-override hack (D-REPRO-3)."""
    if scans is None:
        scans = SCANS
    plant = Plant()
    prev = {1: False, 2: False, 3: False}
    out = []
    for g in range(1, scans + 1):
        healthy = plant.call()
        obs = dict(healthy)
        if fault > 0 and g >= inject:
            obs[sensor] = (fault == 1)
        ed = []
        for s in (1, 2, 3):
            if obs[s] and not prev[s]:
                ed.append(("R", s))
            if prev[s] and not obs[s]:
                ed.append(("F", s))
            prev[s] = obs[s]
        out.append((g, ed, healthy[sensor]))
    return out


def b1_alarms(events):
    """
    B1, spec section 4 (D-B1-2: E-order within a scan; D-B1-3: first alarm used).
    events: list of (scan, edges, real_state). Returns (scan, text, rule_E, rule_O) per alarm, in order.
    """
    k = 0
    alarms = []
    for g, ed, _ in events:
        for e in sorted(ed, key=E.index):
            if e == E[k]:
                k = (k + 1) % 6
            else:
                exp = E[k]
                alarms.append((g, f"expected {exp[0]}{exp[1]} observed {e[0]}{e[1]}", exp[1], e[1]))
                k = 1 if e == E[0] else 0
    return alarms


def b2_alarms(events):
    """
    B2, spec section 11 (tol = 0; D-B2-1 to D-B2-7).
    events: list of (scan, edges, real_state). Returns (scan, text, rule_E, rule_O) per alarm, in order.
    """
    alarms = []
    on_start = {1: None, 2: None, 3: None}
    gap12 = gap23 = gap31 = None
    for g, ed, _ in events:
        # 1. Timeouts due at this scan are evaluated first (D-B2-5).
        for s in (1, 2, 3):
            if on_start[s] is not None and g == on_start[s] + ON_NOM + 1:
                alarms.append((g, f"ON_LONG_S{s}", s, s))
                on_start[s] = None
        if gap12 is not None and g == gap12 + GAP_NOM + 1:
            alarms.append((g, "MISSING_R2", 2, None))
            gap12 = None
        if gap23 is not None and g == gap23 + GAP_NOM + 1:
            alarms.append((g, "MISSING_R3", 3, None))
            gap23 = None
        if gap31 is not None and g == gap31 + GAP31_NOM + 1:
            alarms.append((g, "MISSING_R1", 1, None))
            gap31 = None
        # 2. This scan's edges, in E-order (D-B2-5). Each checks its timer, then restarts its own.
        for kind, s in sorted(ed, key=E.index):
            if kind == "R":
                if s == 1:
                    if gap31 is not None:
                        if g - gap31 != GAP31_NOM:
                            alarms.append((g, "GAP31", 3, 1))
                        gap31 = None
                    on_start[1] = g
                    gap12 = g
                elif s == 2:
                    if gap12 is not None:
                        if g - gap12 != GAP_NOM:
                            alarms.append((g, "GAP12", 1, 2))
                        gap12 = None
                    on_start[2] = g
                    gap23 = g
                else:
                    if gap23 is not None:
                        if g - gap23 != GAP_NOM:
                            alarms.append((g, "GAP23", 2, 3))
                        gap23 = None
                    on_start[3] = g
            else:
                if on_start[s] is not None:
                    if g - on_start[s] < ON_NOM:
                        alarms.append((g, f"ON_SHORT_S{s}", s, s))
                    on_start[s] = None
                if s == 3:
                    gap31 = g
    return alarms


def method_cols(prefix, alarms, sensor, inject):
    """Columns for one method, based on the first alarm only (D-B1-3, D-B2-4)."""
    cols = {f"{prefix}_total_alarms": len(alarms)}
    if not alarms:
        cols.update({f"{prefix}_first_scan": "", f"{prefix}_first_kind": "",
                     f"{prefix}_ruleE": "", f"{prefix}_ruleO": "", f"{prefix}_delay": "",
                     f"{prefix}_ruleE_correct": False, f"{prefix}_ruleO_correct": False})
        return cols
    g, text, rE, rO = alarms[0]
    cols.update({
        f"{prefix}_first_scan": g,
        f"{prefix}_first_kind": text,
        f"{prefix}_ruleE": rE,
        f"{prefix}_ruleO": "" if rO is None else rO,
        f"{prefix}_delay": "" if inject == 0 else g - inject,
        f"{prefix}_ruleE_correct": rE == sensor,
        f"{prefix}_ruleO_correct": rO is not None and rO == sensor,
    })
    return cols


def self_test():
    print("Step 1. Self-test: this code reproduces the verified first alarms")
    print("=" * 76)
    fails = 0
    for label, fault, sensor, inject, b1_exp, b2_exp in VERIFIED:
        ev = simulate(fault, sensor, inject)
        b1 = b1_alarms(ev)
        b2 = b2_alarms(ev)
        g1 = b1[0][0] if b1 else None
        g2 = b2[0][0] if b2 else None
        ok = (g1 == b1_exp and g2 == b2_exp)
        if not ok:
            fails += 1
        print(f"{'PASS' if ok else 'FAIL'}  {label:<8} "
              f"B1 first {str(g1):<6} (expected {str(b1_exp):<6}) "
              f"B2 first {str(g2):<6} (expected {str(b2_exp):<6})")
    print("=" * 76)
    print(f"Self-test failures: {fails}")
    return fails


def sweep():
    rows = []
    for sensor in SENSORS:
        for fault in FAULTS:
            for inject in INJECTIONS:
                ev = simulate(fault, sensor, inject)
                _, edges_at_inj, real_at_inj = ev[inject - 1]
                _, _, prev_real = ev[inject - 2]   # healthy state of the sensor in the scan before injection
                art = "none"
                for kind, s in edges_at_inj:
                    if s == sensor:
                        art = kind
                if fault == 1 and not prev_real:
                    expected_art = "R"
                elif fault == 2 and prev_real:
                    expected_art = "F"
                else:
                    expected_art = "none"
                row = {
                    "run_id": f"S{sensor}_{FAULT_NAME[fault]}_inj{inject}",
                    "sensor": sensor,
                    "fault": FAULT_NAME[fault],
                    "injection": inject,
                    "real_state_before_injection": prev_real,
                    "real_state_at_injection": real_at_inj,
                    "artifact_at_injection": art,
                    "expected_artifact": expected_art,
                    "artifact_matches_expectation": art == expected_art,
                }
                row.update(method_cols("b1", b1_alarms(ev), sensor, inject))
                row.update(method_cols("b2", b2_alarms(ev), sensor, inject))
                rows.append(row)
    return rows

def baseline():
    ev = simulate(0, 1, 0)
    row = {
        "run_id": "baseline_F0", "sensor": 0, "fault": "none", "injection": 0,
        "real_state_before_injection": "", "real_state_at_injection": "",
        "artifact_at_injection": "", "expected_artifact": "",
        "artifact_matches_expectation": "",
    }
    row.update(method_cols("b1", b1_alarms(ev), 0, 0))
    row.update(method_cols("b2", b2_alarms(ev), 0, 0))
    return row
def main():
    fails = self_test()
    if fails:
        print("STOP. Send this output before using the sweep. No sweep file was written.")
        return

    print()
    print("Step 2. Sweep: 120 scenarios through B1 and B2")
    rows = sweep()
    base = baseline()
    all_rows = [base] + rows

    fields = list(all_rows[0].keys())
    with open("sweep_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(all_rows)

    n = len(rows)
    det1_list = [r for r in rows if r["b1_total_alarms"] > 0]
    det2_list = [r for r in rows if r["b2_total_alarms"] > 0]
    d1 = len(det1_list)
    d2 = len(det2_list)
    immediate1 = sum(1 for r in det1_list if r["b1_delay"] == 0)
    immediate2 = sum(1 for r in det2_list if r["b2_delay"] == 0)
    art_ok = sum(1 for r in rows if r["artifact_matches_expectation"])

    print("=" * 76)
    print(f"Scenarios: {n}   (3 sensors x 2 faults x 20 injection cycles)")
    print(f"Artifact at injection matches the rule: {art_ok} of {n}")
    print()
    print(f"B1  detected: {d1} of {n}   (first alarm at injection, delay 0: {immediate1})")
    print(f"    Rule-E correct among detected: {sum(r['b1_ruleE_correct'] for r in det1_list)} of {d1}")
    print(f"    Rule-O correct among detected: {sum(r['b1_ruleO_correct'] for r in det1_list)} of {d1}")
    print()
    print(f"B2  detected: {d2} of {n}   (first alarm at injection, delay 0: {immediate2})")
    print(f"    Rule-E correct among detected: {sum(r['b2_ruleE_correct'] for r in det2_list)} of {d2}")
    print(f"    Rule-O correct among detected: {sum(r['b2_ruleO_correct'] for r in det2_list)} of {d2}")
    print()
    print(f"Baseline F0 over {SCANS} scans: B1 alarms {base['b1_total_alarms']}, "
          f"B2 alarms {base['b2_total_alarms']}")
    print("=" * 76)
    print(f"Written: sweep_results.csv ({len(all_rows)} rows: 1 baseline + {n} scenarios)")


if __name__ == "__main__":
    main()
```
`src\mirror.py`:

```py
"""
mirror.py
Python mirror of FB_Plant and PLC_PRG from Conveyor_Research_P2_Work_2.project.
Stage P5 (validation). Standard library only. Writes no files.
Run with:  python mirror.py
"""

PRODUCT_MM = 100.0
LENGTH_MM = 1000.0
SENSOR_POS_MM = {1: 100.0, 2: 500.0, 3: 900.0}
EPS = 1e-6
SPEED_MM_S = 200.0
CYCLE_S = 0.01


class Plant:
    """Copy of FB_Plant. Called once per PLC scan."""

    def __init__(self):
        self.active = False
        self.diCycle = 0
        self.pos = 0.0

    def call(self):
        if not self.active:                      # IF bRun AND NOT bProductActive
            self.active = True
            self.diCycle = 0
            self.pos = 0.0
        if self.active:                          # IF bRun AND bProductActive
            self.diCycle += 1
            self.pos = float(self.diCycle) * SPEED_MM_S * CYCLE_S
            if self.pos > LENGTH_MM + EPS:       # product has left the belt
                self.active = False
                self.diCycle = 0
                self.pos = 0.0
        healthy = {}
        for s, p in SENSOR_POS_MM.items():
            healthy[s] = self.active and (p - EPS <= self.pos < p + PRODUCT_MM - EPS)
        return healthy


def run(fault, sensor, inject, scans, snap_scans):
    """
    fault:      0 = none, 1 = stuck-ON, 2 = stuck-OFF
    sensor:     1, 2 or 3
    inject:     diInjectCycle (global scan number)
    scans:      number of scans after a cold restart
    snap_scans: set of scan numbers to record
    """
    plant = Plant()
    prev = {1: False, 2: False, 3: False}        # edge memory, starts FALSE
    i_rise = {1: 0, 2: 0, 3: 0}                  # iRise1..3, start at 0
    i_fall = {1: 0, 2: 0, 3: 0}                  # iFall1..3, start at 0
    snaps = {}

    for g in range(1, scans + 1):                # g = diGlobalCycle after increment
        healthy = plant.call()                   # FB_Plant call
        obs = dict(healthy)                      # bS*_Obs := bS*_True
        if fault > 0 and g >= inject:            # injection block
            obs[sensor] = (fault == 1)           # stuck-ON -> TRUE, stuck-OFF -> FALSE

        for s in (1, 2, 3):                      # R_TRIG / F_TRIG and latches
            rise = obs[s] and not prev[s]
            fall = prev[s] and not obs[s]
            prev[s] = obs[s]
            if rise:
                i_rise[s] = plant.diCycle
            if fall:
                i_fall[s] = plant.diCycle

        if g in snap_scans:
            ok = (i_rise[1] == 50 and i_rise[2] == 250 and i_rise[3] == 450
                  and i_fall[1] == 100 and i_fall[2] == 300 and i_fall[3] == 500)
            snaps[g] = {
                "diCycle": plant.diCycle,
                "obs": dict(obs),
                "true": dict(healthy),
                "iRise": dict(i_rise),
                "iFall": dict(i_fall),
                "bP1Pass": ok,
            }
    return snaps


# Recorded CODESYS snapshots (from experiment_log.csv and the screenshots).
# Only values that were actually recorded are listed.
CHECKS = [
    ("run01b  baseline, cold restart, scan 5602", 0, 1, 300, 5602, {
        "diCycle": 91, "obs": {1: True}, "true": {1: True},
        "iRise": {1: 50, 2: 250, 3: 450}, "iFall": {1: 100, 2: 300, 3: 500},
        "bP1Pass": True}),
    ("run02  S1 stuck-ON @300, scan 3647", 1, 1, 300, 3647, {
        "obs": {1: True}, "iRise": {1: 300}, "iFall": {1: 100}}),
    ("run03  S1 stuck-OFF @300, scan 3595", 2, 1, 300, 3595, {
        "diCycle": 88, "obs": {1: False}, "true": {1: True},
        "iRise": {1: 50}, "iFall": {1: 100}}),
    ("run04a S2 stuck-ON @300 (MASKED), scan 395", 1, 2, 300, 395, {
        "diCycle": 395, "obs": {2: True}, "true": {2: False},
        "iRise": {2: 250, 3: 0}, "iFall": {2: 0, 3: 0}}),
    ("run04  S2 stuck-ON @150, scan 1805", 1, 2, 150, 1805, {
        "obs": {2: True}, "true": {2: False},
        "iRise": {2: 150, 3: 450}, "iFall": {2: 0}}),
    ("run04  S2 stuck-ON @150, scan 40357", 1, 2, 150, 40357, {
        "obs": {2: True}, "true": {2: True},
        "iRise": {2: 150}, "iFall": {2: 0}}),
    ("run05  S2 stuck-OFF @275, scan 284", 2, 2, 275, 284, {
        "diCycle": 284, "obs": {2: False}, "true": {2: True},
        "iRise": {2: 250}, "iFall": {2: 275}}),
    ("run05  S2 stuck-OFF @275, scan 6273", 2, 2, 275, 6273, {
        "obs": {2: False}, "true": {2: True},
        "iRise": {2: 250, 3: 450}, "iFall": {2: 275}}),
    ("run06  S3 stuck-ON @350, scan 567", 1, 3, 350, 567, {
        "diCycle": 66, "obs": {3: True}, "true": {3: False},
        "iRise": {3: 350}, "iFall": {3: 0}}),
    ("run06  S3 stuck-ON @350, scan 5069", 1, 3, 350, 5069, {
        "obs": {3: True}, "true": {3: False},
        "iRise": {3: 350}, "iFall": {3: 0}}),
    ("run07  S3 stuck-OFF @475, scan 5177", 2, 3, 475, 5177, {
        "obs": {3: False}, "true": {3: False},
        "iRise": {3: 450, 2: 250}, "iFall": {3: 475, 2: 300}}),
    ("run07  S3 stuck-OFF @475, scan 8482", 2, 3, 475, 8482, {
        "obs": {3: False}, "true": {3: True},
        "iRise": {3: 450}, "iFall": {3: 475}}),
]


def compare_fields(exp, got):
    pairs = []
    if "diCycle" in exp:
        pairs.append(("diCycle", exp["diCycle"], got["diCycle"]))
    if "bP1Pass" in exp:
        pairs.append(("bP1Pass", exp["bP1Pass"], got["bP1Pass"]))
    for s, v in exp.get("obs", {}).items():
        pairs.append((f"obs S{s}", v, got["obs"][s]))
    for s, v in exp.get("true", {}).items():
        pairs.append((f"true S{s}", v, got["true"][s]))
    for s, v in exp.get("iRise", {}).items():
        pairs.append((f"iRise{s}", v, got["iRise"][s]))
    for s, v in exp.get("iFall", {}).items():
        pairs.append((f"iFall{s}", v, got["iFall"][s]))
    return pairs


def main():
    total = 0
    failures = 0
    print("Mirror check against recorded CODESYS results")
    print("=" * 60)
    for label, fault, sensor, inject, scan, exp in CHECKS:
        got = run(fault, sensor, inject, scan, {scan})[scan]
        print(label)
        for name, e, g in compare_fields(exp, got):
            total += 1
            flag = "PASS" if e == g else "FAIL"
            if flag == "FAIL":
                failures += 1
            print(f"   {flag}  {name:<10} expected {str(e):<6} mirror {str(g)}")
    print("=" * 60)
    print(f"Checks: {total}, failures: {failures}")


if __name__ == "__main__":
    main()
```
`src\noise_model.py`:

```py
"""
noise_model.py
Noise model and tolerance-enabled diagnosis algorithms (decisions D-NOISE-1, D-NOISE-2, D-NOISE-6 in docs/decisions_log.md).
Python mirror only; the CODESYS verification covers the ideal model.

Contents
  generate_intervals / run_edges   noisy plant -> observed signals -> edge list   (D-NOISE-6 a-e)
  b1_events, b2_events             fast event-driven B1 and B2 (B2 with tau and G_max)
  b0_from_b2                       B0 = B2 without GAP alarms
  b2_scan_reference                scan-by-scan reference of B2 with tau and G_max (used by the tests only)
Edge format: (scan, kind, sensor) with kind "R" or "F"; alarms: (scan, text, rule_E).
Needs numpy. Standard library otherwise.
"""

import numpy as np

SENSOR_POS = {1: 100.0, 2: 500.0, 3: 900.0}
PRODUCT_MM, LENGTH_MM = 100.0, 1000.0
ON_NOM, GAP_NOM, GAP31_NOM = 50, 200, 51
E_ORDER = [("R", 1), ("F", 1), ("R", 2), ("F", 2), ("R", 3), ("F", 3)]
E_INDEX = {e: i for i, e in enumerate(E_ORDER)}
INF = 10 ** 9


# ---------------------------------------------------------------- plant with noise (D-NOISE-6 a-d)

def generate_intervals(rng, n_products, sigma_j=0.0, sigma_v=0.0, d=0, G=0):
    """
    Returns (intervals, T0) where intervals[k] = list of (rise_scan, fall_scan) of the OBSERVED healthy signal of
    sensor k (ON for rise <= g < fall) and T0 = array of product start offsets (scan of d=0), length n_products + 1.
    """
    n = n_products
    v = np.maximum(0.5, 1.0 + sigma_v * rng.standard_normal(n)) if sigma_v > 0 else np.ones(n)
    last_active = np.floor(LENGTH_MM / (2.0 * v)).astype(np.int64)
    period = last_active + 1                                    # active scans + one reset scan
    gaps = rng.integers(0, G + 1, n) if G > 0 else np.zeros(n, dtype=np.int64)
    T0 = np.zeros(n + 1, dtype=np.int64)
    T0[1:] = np.cumsum(period + gaps)
    delays = rng.integers(0, d + 1, 3) if d > 0 else np.zeros(3, dtype=np.int64)
    intervals = {}
    for k in (1, 2, 3):
        p = SENSOR_POS[k]
        start = np.ceil(p / (2.0 * v)).astype(np.int64)
        end = np.ceil((p + PRODUCT_MM) / (2.0 * v)).astype(np.int64)
        r = T0[:n] + start
        f = T0[:n] + end
        if sigma_j > 0:
            r = np.maximum(r + np.rint(sigma_j * rng.standard_normal(n)).astype(np.int64), 1)
            f = np.maximum(f + np.rint(sigma_j * rng.standard_normal(n)).astype(np.int64), r + 1)
        r = r + delays[k - 1]
        f = f + delays[k - 1]
        intervals[k] = list(zip(r.tolist(), f.tolist()))
    return intervals, T0


def apply_fault(intervals_k, sensor_level, t_f):
    """Observed intervals of the faulty sensor (stuck-ON = level 1, stuck-OFF = level 2) from scan t_f on."""
    out = []
    for r, f in intervals_k:
        if r >= t_f:
            break
        out.append((r, min(f, t_f)))
    if sensor_level == 1:
        if out and out[-1][1] == t_f:
            out[-1] = (out[-1][0], INF)
        else:
            out.append((t_f, INF))
    return out


def edges_from_intervals(intervals, faulty=None, level=0, t_f=0, until=INF):
    """Edge list sorted by scan and then by E order (D-B1-2, D-B2-5). Edges after `until` are dropped."""
    edges = []
    for k in (1, 2, 3):
        iv = apply_fault(intervals[k], level, t_f) if (faulty == k and level) else intervals[k]
        for r, f in iv:
            if r > until:
                break
            edges.append((r, "R", k))
            if f < INF and f <= until:
                edges.append((f, "F", k))
    edges.sort(key=lambda e: (e[0], E_INDEX[(e[1], e[2])]))
    return edges


# ---------------------------------------------------------------- B1 (no timers)

def b1_events(edges, first_only=False):
    k = 0
    alarms = []
    for g, kind, s in edges:
        e = (kind, s)
        if e == E_ORDER[k]:
            k = (k + 1) % 6
        else:
            exp = E_ORDER[k]
            alarms.append((g, f"expected {exp[0]}{exp[1]} observed {kind}{s}", exp[1]))
            if first_only:
                return alarms
            k = 1 if e == E_ORDER[0] else 0
    return alarms


# ---------------------------------------------------------------- B2 with tau and G_max, event-driven

def b2_events(edges, tau=0, gmax=0, end_scan=INF, first_only=False):
    """
    Same logic as methods.b2_alarms with the tolerance rules of D-NOISE-6 (g). Timeouts due at or before the scan of an
    edge are fired first, in (due scan, order) order, then the edges of that scan in E order.
    """
    alarms = []
    on_start = {1: None, 2: None, 3: None}
    gap12 = gap23 = gap31 = None
    on_off = ON_NOM + tau + 1
    miss = GAP_NOM + tau + 1
    miss1 = GAP31_NOM + tau + gmax + 1

    def pending():
        p = []
        for s in (1, 2, 3):
            if on_start[s] is not None:
                p.append((on_start[s] + on_off, s - 1, f"ON_LONG_S{s}", s))
        if gap12 is not None:
            p.append((gap12 + miss, 3, "MISSING_R2", 2))
        if gap23 is not None:
            p.append((gap23 + miss, 4, "MISSING_R3", 3))
        if gap31 is not None:
            p.append((gap31 + miss1, 5, "MISSING_R1", 1))
        return p

    def fire(upto):
        nonlocal gap12, gap23, gap31
        while True:
            p = [x for x in pending() if x[0] <= upto]
            if not p:
                return False
            due, _, text, s = min(p)
            alarms.append((due, text, s))
            if text.startswith("ON_LONG"):
                on_start[s] = None
            elif text == "MISSING_R2":
                gap12 = None
            elif text == "MISSING_R3":
                gap23 = None
            else:
                gap31 = None
            if first_only:
                return True

    for g, kind, s in edges:
        if g > end_scan:
            break
        if fire(g) and first_only:
            return alarms
        if kind == "R":
            if s == 1:
                if gap31 is not None:
                    e = g - gap31
                    if e < GAP31_NOM - tau or e > GAP31_NOM + tau + gmax:
                        alarms.append((g, "GAP31", 1))
                    gap31 = None
                on_start[1] = g
                gap12 = g
            elif s == 2:
                if gap12 is not None:
                    if abs(g - gap12 - GAP_NOM) > tau:
                        alarms.append((g, "GAP12", 2))
                    gap12 = None
                on_start[2] = g
                gap23 = g
            else:
                if gap23 is not None:
                    if abs(g - gap23 - GAP_NOM) > tau:
                        alarms.append((g, "GAP23", 3))
                    gap23 = None
                on_start[3] = g
        else:
            if on_start[s] is not None:
                if g - on_start[s] < ON_NOM - tau:
                    alarms.append((g, f"ON_SHORT_S{s}", s))
                on_start[s] = None
            if s == 3:
                gap31 = g
        if first_only and alarms:
            return alarms
    fire(end_scan)
    return alarms


# Rule E sensor of the two-sensor alarms (as in methods.b2_alarms): GAP12 -> 1, GAP23 -> 2, GAP31 -> 3.
GAP_E = {"GAP12": 1, "GAP23": 2, "GAP31": 3}


def b2_rule_e(alarm):
    g, text, s = alarm
    return GAP_E.get(text, s)


def b0_from_b2(alarms):
    """B0 (D-B0-1): the B2 alarms that involve one sensor only."""
    return [a for a in alarms if not a[1].startswith("GAP")]


# ---------------------------------------------------------------- scan-by-scan reference (tests only)

def b2_scan_reference(edges, scans, tau=0, gmax=0):
    """methods.b2_alarms with parameters tau and G_max, evaluated scan by scan over scans 1..scans."""
    by_scan = {}
    for g, kind, s in edges:
        by_scan.setdefault(g, []).append((kind, s))
    alarms = []
    on_start = {1: None, 2: None, 3: None}
    gap12 = gap23 = gap31 = None
    for g in range(1, scans + 1):
        for s in (1, 2, 3):
            if on_start[s] is not None and g == on_start[s] + ON_NOM + tau + 1:
                alarms.append((g, f"ON_LONG_S{s}", s))
                on_start[s] = None
        if gap12 is not None and g == gap12 + GAP_NOM + tau + 1:
            alarms.append((g, "MISSING_R2", 2))
            gap12 = None
        if gap23 is not None and g == gap23 + GAP_NOM + tau + 1:
            alarms.append((g, "MISSING_R3", 3))
            gap23 = None
        if gap31 is not None and g == gap31 + GAP31_NOM + tau + gmax + 1:
            alarms.append((g, "MISSING_R1", 1))
            gap31 = None
        for kind, s in sorted(by_scan.get(g, []), key=lambda e: E_INDEX[e]):
            if kind == "R":
                if s == 1:
                    if gap31 is not None:
                        e = g - gap31
                        if e < GAP31_NOM - tau or e > GAP31_NOM + tau + gmax:
                            alarms.append((g, "GAP31", 1))
                        gap31 = None
                    on_start[1] = g
                    gap12 = g
                elif s == 2:
                    if gap12 is not None:
                        if abs(g - gap12 - GAP_NOM) > tau:
                            alarms.append((g, "GAP12", 2))
                        gap12 = None
                    on_start[2] = g
                    gap23 = g
                else:
                    if gap23 is not None:
                        if abs(g - gap23 - GAP_NOM) > tau:
                            alarms.append((g, "GAP23", 3))
                        gap23 = None
                    on_start[3] = g
            else:
                if on_start[s] is not None:
                    if g - on_start[s] < ON_NOM - tau:
                        alarms.append((g, f"ON_SHORT_S{s}", s))
                    on_start[s] = None
                if s == 3:
                    gap31 = g
    return alarms

```
`src\noise_run.py`:

```py
"""
noise_run.py
Noise study (decisions D-NOISE-1..8, docs/decisions_log.md section 12; configurations, seeds and sizes in protocol/seeds.json).
For every configuration the runs are generated once per data set (TUNING and TEST) and all tau values are evaluated on the same runs.

Outputs (results/):  noise_healthy.csv, noise_faulty.csv, noise_tau_selection.csv, noise_decision.json,
                     fig_noise_false_alarms.png, fig_noise_isolation.png
Needs numpy and matplotlib. Run from the repository root:  python src/noise_run.py          (full, about 10 minutes; --max-seconds=240 makes it resumable in steps)
                                                           python src/noise_run.py --quick  (about 1/20 size, writes to a temp folder)
"""

import csv
import json
import math
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import noise_model as nm   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL = json.loads((ROOT / "protocol" / "seeds.json").read_text(encoding="utf-8"))
TAUS = PROTOCOL["tau_grid"]
FA_MAX = PROTOCOL["FA_max_per_1000_products"]
ALGOS = ("B0", "B1", "B2")
LEVEL_NAME = {1: "stuck-ON", 2: "stuck-OFF"}
REALISTIC = "11"


# ------------------------------------------------------------------ statistics

def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def mcnemar_exact(a_correct, b_correct):
    """Exact two-sided McNemar test on paired boolean arrays. Returns (a_only, b_only, p): the number of pairs in which
    only a is correct, the number in which only b is correct, and the exact two-sided p value."""
    a, b = np.asarray(a_correct, bool), np.asarray(b_correct, bool)
    a_only = int(np.sum(a & ~b))
    b_only = int(np.sum(~a & b))
    n = a_only + b_only
    if n == 0:
        return a_only, b_only, 1.0
    k = min(a_only, b_only)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return a_only, b_only, min(1.0, 2 * tail)


def median_ci(vals, rng, resamples):
    vals = np.asarray(vals, dtype=float)
    if len(vals) == 0:
        return (float("nan"),) * 3
    meds = []
    chunk = max(1, int(2_000_000 // len(vals)))
    done = 0
    while done < resamples:
        m = min(chunk, resamples - done)
        idx = rng.integers(0, len(vals), (m, len(vals)))
        meds.append(np.median(vals[idx], axis=1))
        done += m
    meds = np.concatenate(meds)
    return (float(np.median(vals)), float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5)))


# ------------------------------------------------------------------ simulation of one configuration

def healthy_runs(cfg, seed, n_products):
    rng = np.random.default_rng(np.random.SeedSequence([seed, 0]))
    iv, T0 = nm.generate_intervals(rng, n_products, cfg["sigma_j"], cfg["sigma_v"], cfg["d"], cfg["G"])
    edges = nm.edges_from_intervals(iv)
    end = int(T0[-1])
    out = {}
    a1 = nm.b1_events(edges)
    out[("B1", None)] = a1
    for tau in TAUS:
        a2 = nm.b2_events(edges, tau, cfg["G"], end_scan=end)
        out[("B2", tau)] = a2
        out[("B0", tau)] = nm.b0_from_b2(a2)
    rows = []
    for (algo, tau), alarms in out.items():
        slots = set()
        for a in alarms:
            slots.add(min(n_products - 1, int(np.searchsorted(T0, a[0], side="left")) - 1))
        k = len(slots)
        lo, hi = wilson(k, n_products)
        rows.append({"algo": algo, "tau": "" if tau is None else tau, "products": n_products,
                     "alarm_products": k, "total_alarms": len(alarms),
                     "fa_per_1000": 1000 * k / n_products, "wilson_lo_per_1000": 1000 * lo,
                     "wilson_hi_per_1000": 1000 * hi})
    return rows


def faulty_runs(cfg, seed, n_per_cell):
    """Returns per (algo, tau, level) dict of arrays: sensor, correct, detected, prefault, delay (nan if none)."""
    res = {}
    for sensor in (1, 2, 3):
        for level in (1, 2):
            cell = (sensor - 1) * 2 + level
            rng = np.random.default_rng(np.random.SeedSequence([seed, cell]))
            for i in range(n_per_cell):
                t_f = 1002 + int(rng.integers(0, 501))
                until = t_f + 1503
                iv, _ = nm.generate_intervals(rng, 12, cfg["sigma_j"], cfg["sigma_v"], cfg["d"], cfg["G"])
                edges = nm.edges_from_intervals(iv, faulty=sensor, level=level, t_f=t_f, until=until)
                first = {("B1", None): nm.b1_events(edges, first_only=True)}
                for tau in TAUS:
                    a2 = nm.b2_events(edges, tau, cfg["G"], end_scan=until)
                    first[("B2", tau)] = a2[:1]
                    first[("B0", tau)] = nm.b0_from_b2(a2)[:1]
                for key, alarms in first.items():
                    algo = key[0]
                    rec = res.setdefault((algo, key[1], level), {"sensor": [], "correct": [], "detected": [],
                                                                  "prefault": [], "delay": []})
                    if not alarms:
                        rec["sensor"].append(sensor); rec["correct"].append(False); rec["detected"].append(False)
                        rec["prefault"].append(False); rec["delay"].append(np.nan)
                        continue
                    a = alarms[0]
                    e = nm.b2_rule_e(a) if algo in ("B0", "B2") else a[2]
                    pre = a[0] < t_f
                    rec["sensor"].append(sensor)
                    rec["prefault"].append(pre)
                    rec["detected"].append(not pre)
                    rec["correct"].append((not pre) and e == sensor)
                    rec["delay"].append(np.nan if pre else a[0] - t_f)
    for v in res.values():
        for k in v:
            v[k] = np.array(v[k])
    return res


def faulty_rows(res, boot_rng, resamples, with_ci):
    rows = []
    for (algo, tau, level), r in sorted(res.items(), key=lambda kv: (kv[0][0], -1 if kv[0][1] is None else kv[0][1], kv[0][2])):
        n = len(r["correct"])
        kc = int(r["correct"].sum())
        lo, hi = wilson(kc, n)
        dl = r["delay"][~np.isnan(r["delay"])]
        if with_ci and len(dl):
            med, dlo, dhi = median_ci(dl, boot_rng, resamples)
        else:
            med = float(np.median(dl)) if len(dl) else float("nan")
            dlo = dhi = float("nan")
        rows.append({"algo": algo, "tau": "" if tau is None else tau, "level": LEVEL_NAME[level], "runs": n,
                     "detected": int(r["detected"].sum()), "prefault_alarms": int(r["prefault"].sum()),
                     "correct": kc, "correct_rate": kc / n, "correct_wilson_lo": lo, "correct_wilson_hi": hi,
                     "delay_median": med, "delay_ci_lo": dlo, "delay_ci_hi": dhi})
    return rows


# ------------------------------------------------------------------ decision rule (D-NOISE-7, D-NOISE-8)

def fa_ok(row):
    return row["wilson_hi_per_1000"] <= FA_MAX


def select_taus(h_rows, f_rows):
    """tau_0 and tau_2 from TUNING rows of one configuration. Returns (tau0 or None, tau2)."""
    def fa(algo, tau):
        return next(r for r in h_rows if r["algo"] == algo and r["tau"] == tau)

    def acc_on(algo, tau):
        return next(r for r in f_rows if r["algo"] == algo and r["tau"] == tau and r["level"] == "stuck-ON")["correct_rate"]

    tau0 = next((t for t in TAUS if fa_ok(fa("B0", t)) and acc_on("B0", t) >= 0.99), None)
    ok2 = [t for t in TAUS if fa_ok(fa("B2", t))]
    tau2 = ok2[0] if ok2 else min(TAUS, key=lambda t: (fa("B2", t)["fa_per_1000"], t))
    return tau0, tau2


def decide(h_tune, f_tune, h_test, f_test, res_test):
    tau0, tau2 = select_taus(h_tune, f_tune)
    out = {"tau_0_from_tuning": tau0, "tau_2_from_tuning": tau2}
    if tau0 is None:
        out.update({"branch": 2, "reason": "no tau gives B0 FA-OK with stuck-ON isolation >= 99 % on the tuning runs"})
        return out
    fa0 = next(r for r in h_test if r["algo"] == "B0" and r["tau"] == tau0)
    acc0 = next(r for r in f_test if r["algo"] == "B0" and r["tau"] == tau0 and r["level"] == "stuck-ON")
    out["test_B0_false_alarms_per_1000"] = fa0["fa_per_1000"]
    out["test_B0_false_alarms_wilson_hi_per_1000"] = fa0["wilson_hi_per_1000"]
    out["test_B0_stuck_ON_isolation"] = acc0["correct_rate"]
    c0 = res_test[("B0", tau0, 1)]["correct"]
    tests = {}
    for other, tau in (("B1", None), ("B2", tau2)):
        co = res_test[(other, tau, 1)]["correct"]
        other_only, b0_only, p = mcnemar_exact(co, c0)       # (only other correct, only B0 correct, p)
        tests[other] = {"other_correct_b0_wrong": other_only, "b0_correct_other_wrong": b0_only, "p": p,
                        "b0_significantly_worse": bool(p < 0.05 and other_only > b0_only),
                        "b0_significantly_better": bool(p < 0.05 and b0_only > other_only)}
    out["mcnemar_stuck_ON"] = tests
    worse = any(t["b0_significantly_worse"] for t in tests.values())
    conds = fa_ok(fa0) and acc0["correct_rate"] >= 0.99
    if worse:
        out.update({"branch": 2, "reason": "B1 or B2 significantly better than B0 on stuck-ON isolation (test runs)"})
    elif conds:
        out.update({"branch": 1, "reason": "B0 dominates in this setting"})
    else:
        out.update({"branch": 3, "reason": "tuning not confirmed on the test runs (false-alarm or 99 % isolation condition fails)"})
    return out


# ------------------------------------------------------------------ main

def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run_one_config(idx, cfg, sizes, bases, resamples, boot_seed):
    """Everything for one configuration (tuning + test). The bootstrap generator is seeded per configuration so that
    configurations can be computed in separate sessions and give the same numbers."""
    boot_rng = np.random.default_rng(boot_seed + int(idx))
    data, h_all, f_all = {}, [], []
    for name in ("tuning", "test"):
        seed = bases[name] + int(idx)
        n_h, n_f = sizes[name]
        h = healthy_runs(cfg, seed, n_h)
        res = faulty_runs(cfg, seed, n_f)
        f = faulty_rows(res, boot_rng, resamples, with_ci=(name == "test"))
        data[name] = (h, f, res)
        h_all += [{"set": name, "config": int(idx), "name": cfg["name"], **r} for r in h]
        f_all += [{"set": name, "config": int(idx), "name": cfg["name"], **r} for r in f]
    dec = decide(data["tuning"][0], data["tuning"][1], data["test"][0], data["test"][1], data["test"][2])
    dec.update({"config": int(idx), "name": cfg["name"]})
    return {"healthy": h_all, "faulty": f_all, "decision": dec}


def main():
    quick = "--quick" in sys.argv
    max_seconds = next((float(a.split("=")[1]) for a in sys.argv if a.startswith("--max-seconds=")), 1e9)
    out_dir = Path(tempfile.mkdtemp(prefix="noise_quick_")) if quick else ROOT / "results"
    cache = out_dir / ".noise_cache"
    cache.mkdir(exist_ok=True)
    scale = 20 if quick else 1
    resamples = 200 if quick else PROTOCOL["bootstrap_resamples"]
    sizes = {"tuning": (PROTOCOL["tuning"]["healthy_products"] // scale, PROTOCOL["tuning"]["faulty_runs_per_cell"] // scale),
             "test": (PROTOCOL["test"]["healthy_products"] // scale, PROTOCOL["test"]["faulty_runs_per_cell"] // scale)}
    bases = {"tuning": PROTOCOL["tuning_base"], "test": PROTOCOL["test_base"]}
    t0 = time.time()
    for idx, cfg in PROTOCOL["configurations"].items():
        f = cache / f"config_{int(idx):02d}.json"
        if f.exists():
            continue
        if time.time() - t0 > max_seconds:
            print("time budget reached; run again to continue", flush=True)
            return
        part = run_one_config(idx, cfg, sizes, bases, resamples, 12345)
        f.write_text(json.dumps(part, default=float), encoding="utf-8")
        d = part["decision"]
        print(f"config {idx:>2} {cfg['name']:<22} tau_0={d['tau_0_from_tuning']} tau_2={d['tau_2_from_tuning']} "
              f"branch={d['branch']}   [{time.time() - t0:.0f} s]", flush=True)
    parts = [json.loads((cache / f"config_{int(i):02d}.json").read_text(encoding="utf-8")) for i in PROTOCOL["configurations"]]
    all_h = [r for p in parts for r in p["healthy"]]
    all_f = [r for p in parts for r in p["faulty"]]
    decs = [p["decision"] for p in parts]
    sel = [{k: v for k, v in d.items() if not isinstance(v, dict)} for d in decs]
    write_csv(out_dir / "noise_healthy.csv", all_h)
    write_csv(out_dir / "noise_faulty.csv", all_f)
    write_csv(out_dir / "noise_tau_selection.csv", sel)
    decisions = next(d for d in decs if d["config"] == int(REALISTIC))
    headline = {"setting": "realistic (configuration 11)", "FA_max_per_1000_products": FA_MAX,
                "decision": decisions, "quick_run": quick}
    with open(out_dir / "noise_decision.json", "w", encoding="utf-8") as f:
        json.dump(headline, f, indent=1, sort_keys=True, default=float)
        f.write("\n")
    make_figures(all_h, all_f, out_dir)
    print(f"Written to {out_dir}")
    print(f"HEADLINE (realistic setting): branch {decisions['branch']} - {decisions['reason']}")


def make_figures(all_h, all_f, out_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, algo in zip(axes, ("B0", "B2")):
        for idx in ("0", "1", "2", "3", "4"):
            pts = [(r["tau"], r["fa_per_1000"]) for r in all_h
                   if r["set"] == "test" and r["config"] == int(idx) and r["algo"] == algo]
            pts.sort()
            name = PROTOCOL["configurations"][idx]["name"]
            ax.plot([p[0] for p in pts], [max(p[1], 0.05) for p in pts], marker="o", label=name)
        ax.axhline(FA_MAX, color="k", linestyle="--", linewidth=1, label="FA_max")
        ax.set_yscale("log")
        ax.set_xlabel("tolerance tau (scans)")
        ax.set_title(f"{algo}: healthy products with a false alarm (test runs)")
    axes[0].set_ylabel("per 1000 products (zero plotted at 0.05)")
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out_dir / "fig_noise_false_alarms.png", dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(6, 4))
    for algo in ("B0", "B2"):
        pts = sorted((r["tau"], r["correct_rate"]) for r in all_f
                     if r["set"] == "test" and r["config"] == int(REALISTIC) and r["algo"] == algo and r["level"] == "stuck-ON")
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label=algo)
    b1 = next(r["correct_rate"] for r in all_f if r["set"] == "test" and r["config"] == int(REALISTIC)
              and r["algo"] == "B1" and r["level"] == "stuck-ON")
    ax.axhline(b1, color="gray", linestyle=":", label="B1")
    ax.axhline(0.99, color="k", linestyle="--", linewidth=1, label="99 %")
    ax.set_xlabel("tolerance tau (scans)")
    ax.set_ylabel("stuck-ON runs with the correct sensor")
    ax.set_title("Realistic setting, test runs")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out_dir / "fig_noise_isolation.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()

```
`src\oracle.py`:

```py
"""
oracle.py
Oracle diagnoser, ideal model (decision D-ORACLE-1, docs/decisions_log.md section 12). POST HOC, reported as a benchmark.

The oracle keeps every hypothesis (sensor k, level phi, start time t_f in 2..501) plus "healthy" that is
consistent with the observed signals up to the current scan. The healthy phase is known (the plant is the
verified mirror). It reports
    t_det = first scan at which "healthy" is eliminated,
    t_loc = first scan at which all surviving faulty hypotheses name the same sensor.
Delay is split into a physical part (t_vis - t_f, the fault is not yet visible) and an algorithmic part
(t_alarm - t_vis). In the ideal model t_det equals t_vis by construction.

Needs numpy (requirements-dev.txt). Run from the repository root after allphase.py:  python src/oracle.py
Writes results/oracle_501.csv and results/oracle_summary.json.
"""

import csv
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mirror import Plant   # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"
H = 1503                      # horizon: three product periods
T_GRID = range(2, 502)
NEVER = H + 1


def healthy_matrix():
    p = Plant()
    m = np.zeros((H + 1, 3), dtype=bool)          # row g = scan g (row 0 unused)
    for g in range(1, H + 1):
        h = p.call()
        m[g] = [h[1], h[2], h[3]]
    return m


def observed(healthy, sensor, level, t_f):
    obs = healthy.copy()
    obs[t_f:, sensor - 1] = (level == 1)
    return obs


def build_hypotheses(healthy):
    hyps, meta = [healthy[None, :, :]], [(0, 0, 0)]       # healthy first
    for sensor in (1, 2, 3):
        for level in (1, 2):
            for t_f in T_GRID:
                hyps.append(observed(healthy, sensor, level, t_f)[None, :, :])
                meta.append((sensor, level, t_f))
    return np.concatenate(hyps, axis=0), meta


def first_divergence(hyps, truth):
    """For each hypothesis, the first scan g >= 1 at which its observed signals differ from the truth."""
    diff = (hyps[:, 1:, :] != truth[None, 1:, :]).any(axis=2)      # shape (n, H)
    has = diff.any(axis=1)
    first = np.where(has, diff.argmax(axis=1) + 1, NEVER)
    return first


def main():
    healthy = healthy_matrix()
    hyps, meta = build_hypotheses(healthy)
    sensors = np.array([m[0] for m in meta])
    rows = []
    for sensor in (1, 2, 3):
        for level in (1, 2):
            for t_f in T_GRID:
                truth = observed(healthy, sensor, level, t_f)
                d = first_divergence(hyps, truth)
                t_det = int(d[0])                                   # healthy is hypothesis 0
                s_other = [int(d[sensors == k].max()) for k in (1, 2, 3) if k != sensor]
                t_loc = max(s_other)
                rows.append({"sensor": sensor, "fault": "stuck-ON" if level == 1 else "stuck-OFF",
                             "t_f": t_f, "t_det": t_det, "t_loc": t_loc if t_loc < NEVER else "",
                             "t_loc_minus_t_det": (t_loc - t_det) if t_loc < NEVER else ""})
    with open(RESULTS / "oracle_501.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    # compare with the algorithms (allphase_501.csv)
    with open(RESULTS / "allphase_501.csv", encoding="utf-8") as f:
        ap = {(int(r["sensor"]), r["fault"], int(r["t_f"])): r for r in csv.DictReader(f)}
    summary = {"hypotheses": len(meta), "horizon_scans": H, "scenarios": len(rows)}
    unresolved = [r for r in rows if r["t_loc"] == ""]
    summary["not_localised_within_horizon"] = len(unresolved)
    diffs = [r["t_loc_minus_t_det"] for r in rows if r["t_loc"] != ""]
    summary["t_loc_minus_t_det"] = {"min": min(diffs), "max": max(diffs), "equal_zero": sum(1 for x in diffs if x == 0)}
    mism = [r for r in rows if int(ap[(r["sensor"], r["fault"], r["t_f"])]["t_vis"]) != r["t_det"]]
    summary["t_det_differs_from_t_vis"] = len(mism)
    phys = {f: [int(ap[(r["sensor"], f, r["t_f"])]["t_vis"]) - r["t_f"] for r in rows if r["fault"] == f and r["sensor"] == r["sensor"]]
            for f in ("stuck-ON", "stuck-OFF")}
    summary["physical_delay_t_vis_minus_t_f"] = {f: {"median": st.median(v), "min": min(v), "max": max(v)}
                                                 for f, v in phys.items()}
    algo = {}
    for m in ("B0", "B1", "B2", "B3"):
        algo[m] = {}
        for f in ("stuck-ON", "stuck-OFF"):
            sub = [(r, ap[(r["sensor"], r["fault"], r["t_f"])]) for r in rows if r["fault"] == f]
            vals = [int(a[f"{m}_scan"]) - r["t_loc"] for r, a in sub if a[f"{m}_scan"] != "" and r["t_loc"] != ""]
            before = sum(1 for v in vals if v < 0)
            algo[m][f] = {"n": len(vals), "median_t_alarm_minus_t_loc": st.median(vals),
                          "min": min(vals), "max": max(vals), "alarm_before_t_loc": before,
                          "alarm_at_t_loc": sum(1 for v in vals if v == 0)}
    summary["algorithm_alarm_minus_t_loc"] = algo
    with open(RESULTS / "oracle_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"Oracle, ideal model: {len(rows)} scenarios, {len(meta)} hypotheses, horizon {H} scans")
    print("=" * 78)
    print(f"not localised within the horizon: {len(unresolved)}")
    print(f"t_loc - t_det: min {summary['t_loc_minus_t_det']['min']}, max {summary['t_loc_minus_t_det']['max']}, "
          f"equal to 0 in {summary['t_loc_minus_t_det']['equal_zero']} of {len(diffs)}")
    print(f"t_det differs from t_vis (allphase_501.csv): {len(mism)}")
    for m in ("B0", "B1", "B2", "B3"):
        for f in ("stuck-ON", "stuck-OFF"):
            a = algo[m][f]
            print(f"{m} {f:<9} alarm - t_loc: median {a['median_t_alarm_minus_t_loc']:>6}  "
                  f"min {a['min']:>5} max {a['max']:>5}   before t_loc {a['alarm_before_t_loc']}, at t_loc {a['alarm_at_t_loc']}")
    print("=" * 78)


if __name__ == "__main__":
    main()

```
`src\reproduce_paper.py`:

```py
"""
reproduce_paper.py

Recomputes every quantitative claim in the results and discussion sections of the paper
from the code in this folder, and checks each one against the value printed in the paper.
A line marked FAIL means the code and the paper disagree and must be reconciled before submission.

Standard library only. Run from the repository root with:
    python src/reproduce_paper.py

Nothing is written to disk.
"""

import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mirror import Plant                                   # noqa: E402
from methods import simulate, b1_alarms, b2_alarms         # noqa: E402

MAIN_GRID = list(range(25, 501, 25))        # 20 injection moments
SHIFTED_GRID = list(range(13, 489, 25))     # 20 moments, shifted by 12 scans
ALL_MOMENTS = list(range(2, 501))           # every moment 2..500 (post hoc)

results = []


def check(name, got, expected):
    ok = got == expected
    results.append(ok)
    flag = "PASS" if ok else "FAIL"
    print(f"  {flag}  {name:<58} code {str(got):<14} paper {expected}")


def first_b3(a1, a2):
    """B3 (D-B3-1..3): first alarm = later of B1's and B2's first alarms."""
    if not a1 or not a2:
        return None
    g1, _, e1, o1 = a1[0]
    g2, _, e2, o2 = a2[0]
    first = max(g1, g2)
    rule_e = e1 if e1 == e2 else None            # None = ambiguous
    rule_o = o1 if (o2 is not None and o1 == o2) else None
    return dict(first=first, e=rule_e, o=rule_o, g1=g1, g2=g2)


def run_grid(injections):
    """One row per scenario: sensor, fault, injection, B1 alarms, B2 alarms, B3 result, events."""
    rows = []
    for sensor in (1, 2, 3):
        for fault in (1, 2):                     # 1 = stuck-ON, 2 = stuck-OFF
            for inj in injections:
                ev = simulate(fault, sensor, inj)
                a1 = b1_alarms(ev)
                a2 = b2_alarms(ev)
                rows.append(dict(sensor=sensor, fault=fault, inj=inj,
                                 a1=a1, a2=a2, b3=first_b3(a1, a2)))
    return rows


def summary(rows, label):
    """Counts for one grid, as they appear in Tables 2 and 5 of the paper."""
    out = {}
    for m, key in (("B1", "a1"), ("B2", "a2")):
        det = [r for r in rows if r[key]]
        out[m] = dict(
            detected=len(det),
            zero_delay=sum(1 for r in det if r[key][0][0] == r["inj"]),
            ruleE=sum(1 for r in det if r[key][0][2] == r["sensor"]),
            ruleE_on=sum(1 for r in det if r[key][0][2] == r["sensor"] and r["fault"] == 1),
            ruleE_off=sum(1 for r in det if r[key][0][2] == r["sensor"] and r["fault"] == 2),
            ruleO_issued=sum(1 for r in det if r[key][0][3] is not None),
            ruleO=sum(1 for r in det if r[key][0][3] == r["sensor"]),
        )
    det3 = [r for r in rows if r["b3"]]
    issued_e = [r for r in det3 if r["b3"]["e"] is not None]
    issued_o = [r for r in det3 if r["b3"]["o"] is not None]
    out["B3"] = dict(
        detected=len(det3),
        zero_delay=sum(1 for r in det3 if r["b3"]["first"] == r["inj"]),
        ruleE=sum(1 for r in issued_e if r["b3"]["e"] == r["sensor"]),
        ruleE_issued=len(issued_e),
        ruleE_on_issued=sum(1 for r in issued_e if r["fault"] == 1),
        ruleE_on_correct=sum(1 for r in issued_e if r["fault"] == 1 and r["b3"]["e"] == r["sensor"]),
        ambiguous=sum(1 for r in det3 if r["b3"]["e"] is None),
        ruleO=sum(1 for r in issued_o if r["b3"]["o"] == r["sensor"]),
        ruleO_issued=len(issued_o),
        ruleE_correct_all=sum(1 for r in det3 if r["b3"]["e"] == r["sensor"]),
    )
    return out


def delay_stats(rows, method, fault):
    """Table 3 columns: delay > 0 (n, median, range), delay 0 count, delay from first visibility."""
    key = {"B1": "a1", "B2": "a2"}.get(method)
    delays, zero = [], 0
    for r in rows:
        if r["fault"] != fault:
            continue
        if method == "B3":
            if not r["b3"]:
                continue
            g = r["b3"]["first"]
        else:
            if not r[key]:
                continue
            g = r[key][0][0]
        d = g - r["inj"]
        if d == 0:
            zero += 1
        else:
            delays.append(d)
    return delays, zero


def visibility_delays(rows, method, fault):
    """Delay from first visibility (D-LOG-3, post hoc analysis)."""
    healthy = {}
    vals = []
    for r in rows:
        if r["fault"] != fault:
            continue
        if method == "B3":
            if not r["b3"]:
                continue
            g = r["b3"]["first"]
        else:
            key = "a1" if method == "B1" else "a2"
            if not r[key]:
                continue
            g = r[key][0][0]
        sensor, inj = r["sensor"], r["inj"]
        if sensor not in healthy:
            p = Plant()
            healthy[sensor] = {t: p.call()[sensor] for t in range(1, 3001)}
        phi = (fault == 1)
        tx = next((t for t in range(inj, 3001) if healthy[sensor][t] != phi), None)
        if tx is not None:
            vals.append(g - tx)
    return vals


def main():
    print("Reproducing the paper's results (main grid, 120 scenarios)")
    print("=" * 96)
    rows = run_grid(MAIN_GRID)
    s = summary(rows, "main")

    print("Table 2. Detection and localization")
    check("B1 detected", s["B1"]["detected"], 120)
    check("B2 detected", s["B2"]["detected"], 120)
    check("B3 detected", s["B3"]["detected"], 120)
    check("B1 first alarm at injection (delay 0)", s["B1"]["zero_delay"], 38)
    check("B2 first alarm at injection (delay 0)", s["B2"]["zero_delay"], 21)
    check("B3 first alarm at injection (delay 0)", s["B3"]["zero_delay"], 6)
    check("B1 rule E correct, total", s["B1"]["ruleE"], 82)
    check("B1 rule E correct, stuck-ON", s["B1"]["ruleE_on"], 22)
    check("B1 rule E correct, stuck-OFF", s["B1"]["ruleE_off"], 60)
    check("B2 rule E correct, total", s["B2"]["ruleE"], 104)
    check("B2 rule E correct, stuck-ON", s["B2"]["ruleE_on"], 44)
    check("B2 rule E correct, stuck-OFF", s["B2"]["ruleE_off"], 60)
    check("B3 rule E correct, total", s["B3"]["ruleE_correct_all"], 70)
    check("B3 rule E answers issued", s["B3"]["ruleE_issued"], 74)
    check("B3 rule E ambiguous", s["B3"]["ambiguous"], 46)
    check("B3 rule E correct, stuck-ON (of 14 issued)", s["B3"]["ruleE_on_correct"], 10)
    check("B3 rule E issued, stuck-ON", s["B3"]["ruleE_on_issued"], 14)
    check("B1 rule O correct, total", s["B1"]["ruleO"], 38)
    check("B1 rule O issued", s["B1"]["ruleO_issued"], 120)
    check("B2 rule O correct, total", s["B2"]["ruleO"], 57)
    check("B2 rule O issued", s["B2"]["ruleO_issued"], 63)
    check("B3 rule O correct, total", s["B3"]["ruleO"], 32)
    check("B3 rule O issued", s["B3"]["ruleO_issued"], 32)

    print("\nSection 6.4. Combined rule and overlap of B1 and B2")
    both = only1 = only2 = neither = 0
    diff_scan = 0
    diff_sensor = 0
    diff_sensor_on = 0
    b3_later_b2 = b3_later_b1 = 0
    b3_wrong = []
    for r in rows:
        if not (r["a1"] and r["a2"]):
            continue
        c1 = r["a1"][0][2] == r["sensor"]
        c2 = r["a2"][0][2] == r["sensor"]
        if c1 and c2:
            both += 1
        elif c1:
            only1 += 1
        elif c2:
            only2 += 1
        else:
            neither += 1
        if r["a1"][0][0] != r["a2"][0][0]:
            diff_scan += 1
        if r["a1"][0][2] != r["a2"][0][2]:
            diff_sensor += 1
            diff_sensor_on += (r["fault"] == 1)
        if r["b3"]:
            b3_later_b2 += r["b3"]["first"] > r["b3"]["g2"]
            b3_later_b1 += r["b3"]["first"] > r["b3"]["g1"]
            if r["b3"]["e"] is not None and r["b3"]["e"] != r["sensor"]:
                b3_wrong.append((r["sensor"], r["fault"], r["inj"]))
    check("both B1 and B2 correct", both, 70)
    check("only B1 correct", only1, 12)
    check("only B2 correct", only2, 34)
    check("neither correct", neither, 4)
    check("B1 and B2 first alarms on different scans", diff_scan, 114)
    check("B1 and B2 name different sensors", diff_sensor, 46)
    check("   ... of which stuck-ON", diff_sensor_on, 46)
    check("B3 first alarm later than B2", b3_later_b2, 80)
    check("B3 first alarm later than B1", b3_later_b1, 34)
    check("B3 wrong committed answers", len(b3_wrong), 4)

    print("\nTable 3. Detection delay (scans), main grid")
    for m in ("B1", "B2", "B3"):
        for fault, name in ((1, "ON"), (2, "OFF")):
            d, zero = delay_stats(rows, m, fault)
            n = len(d)
            med = st.median(d) if d else None
            rng = (min(d), max(d)) if d else None
            expected = PAPER_TABLE3.get((m, name))
            check(f"{m} {name}: delay>0 n, median, range, delay0",
                  (n, med, rng, zero), expected)

    print("\nSection 6.3. Delay measured from first visibility, main grid")
    for m, name, expected in VIS_EXPECTED:
        fault = 1 if name == "ON" else 2
        vals = visibility_delays(rows, m, fault)
        check(f"{m} {name}: visibility median, range",
              (st.median(vals), (min(vals), max(vals))), expected)

    print("\nSection 6.5 and Table 5. Sensitivity to the injection grid (post hoc)")
    shifted = summary(run_grid(SHIFTED_GRID), "shifted")
    check("shifted grid n=120: B1 rule E correct", shifted["B1"]["ruleE"], 80)
    check("shifted grid: B2 rule E correct", shifted["B2"]["ruleE"], 104)
    check("shifted grid: B3 rule E correct / issued",
          (shifted["B3"]["ruleE_correct_all"], shifted["B3"]["ruleE_issued"]), (68, 72))

    all_rows = run_grid(ALL_MOMENTS)
    every = summary(all_rows, "all")
    check("every moment n=2994: B1 rule E correct", every["B1"]["ruleE"], 1998)
    check("every moment: B2 rule E correct", every["B2"]["ruleE"], 2594)
    check("every moment: B3 rule E correct / issued",
          (every["B3"]["ruleE_correct_all"], every["B3"]["ruleE_issued"]), (1698, 1798))
    on = [r for r in all_rows if r["fault"] == 1]
    off = [r for r in all_rows if r["fault"] == 2]
    check("every moment, stuck-ON: B1 correct of 1497",
          sum(1 for r in on if r["a1"] and r["a1"][0][2] == r["sensor"]), 501)
    check("every moment, stuck-ON: B2 correct of 1497",
          sum(1 for r in on if r["a2"] and r["a2"][0][2] == r["sensor"]), 1097)
    check("every moment, stuck-ON: B3 correct of 1497",
          sum(1 for r in on if r["b3"] and r["b3"]["e"] == r["sensor"]), 201)
    check("every moment, stuck-OFF: B1 correct of 1497",
          sum(1 for r in off if r["a1"] and r["a1"][0][2] == r["sensor"]), 1497)
    check("every moment, stuck-OFF: B2 correct of 1497",
          sum(1 for r in off if r["a2"] and r["a2"][0][2] == r["sensor"]), 1497)
    check("every moment, stuck-OFF: B3 correct of 1497",
          sum(1 for r in off if r["b3"] and r["b3"]["e"] == r["sensor"]), 1497)

    print("\nSection 5.1 and 5.3. Artifacts and healthy runs")
    artifacts = 0
    for r in rows:
        ev = simulate(r["fault"], r["sensor"], r["inj"])
        if any(s == r["sensor"] and kind in ("R", "F")
               for kind, s in ev[r["inj"] - 1][1]):
            artifacts += 1
    check("scenarios with an artifact at injection", artifacts, 60)
    base_a1 = b1_alarms(simulate(0, 1, 0))
    base_a2 = b2_alarms(simulate(0, 1, 0))
    check("healthy 3000 scans: B1 + B2 alarms", len(base_a1) + len(base_a2), 0)

    print("=" * 96)
    failed = results.count(False)
    print(f"Checks: {len(results)}   PASS: {len(results) - failed}   FAIL: {failed}")
    return 0 if failed == 0 else 1


# Expected values copied from the paper, Table 3 (n, median, range, delay-0 count).
PAPER_TABLE3 = {
    ("B1", "ON"): (22, 200.0, (51, 350), 38),
    ("B1", "OFF"): (60, 401.0, (101, 676), 0),
    ("B2", "ON"): (42, 51.0, (1, 51), 18),
    ("B2", "OFF"): (57, 251.0, (1, 527), 3),
    ("B3", "ON"): (54, 51.0, (25, 350), 6),
    ("B3", "OFF"): (60, 425.5, (101, 676), 0),
}

# Expected values copied from the paper, delay from first visibility (median, range).
VIS_EXPECTED = [
    ("B1", "ON", (0.0, (0, 350))),
    ("B2", "ON", (50.0, (0, 51))),
    ("B1", "OFF", (200.0, (101, 676))),
    ("B2", "OFF", (1.0, (0, 502))),
]


if __name__ == "__main__":
    sys.exit(main())

```
`tests\test_allphase_oracle.py`:

```py
"""Group A analyses (ideal model): consistency with the baseline and internal checks."""

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def _rows(name):
    with open(ROOT / "results" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_allphase_restricted_to_2_500_equals_baseline_every_moment():
    rows = [r for r in _rows("allphase_501.csv") if int(r["t_f"]) <= 500]
    on = [r for r in rows if r["fault"] == "stuck-ON"]
    assert len(on) == 1497
    assert sum(int(r["B1_correct"]) for r in on) == 501
    assert sum(int(r["B2_correct"]) for r in on) == 1097
    assert sum(int(r["B3_correct"]) for r in on) == 201
    off = [r for r in rows if r["fault"] == "stuck-OFF"]
    assert all(int(r[f"{m}_correct"]) == 1 for r in off for m in ("B1", "B2", "B3"))


def test_allphase_has_3000_scenarios_and_b0_is_perfect_in_the_ideal_model():
    rows = _rows("allphase_501.csv")
    assert len(rows) == 3000
    assert all(int(r["B0_correct"]) == 1 for r in rows)


def test_two_period_differences_are_only_start_up_of_sensor_1():
    p = ROOT / "results" / "two_period_check.csv"
    if not p.exists():
        return
    for r in _rows("two_period_check.csv"):
        assert r["sensor"] == "1" and int(r["t_f"]) <= 50


def test_oracle_detection_time_equals_first_visibility():
    s = json.loads((ROOT / "results" / "oracle_summary.json").read_text(encoding="utf-8"))
    assert s["scenarios"] == 3000 and s["t_det_differs_from_t_vis"] == 0
    assert s["not_localised_within_horizon"] == 0
    assert s["t_loc_minus_t_det"]["max"] == 0


def test_noise_decision_file_is_consistent_with_the_rule():
    d = json.loads((ROOT / "results" / "noise_decision.json").read_text(encoding="utf-8"))
    assert d["quick_run"] is False and d["FA_max_per_1000_products"] == 1.0
    dec = d["decision"]
    if dec["branch"] == 1:
        assert dec["test_B0_false_alarms_wilson_hi_per_1000"] <= 1.0
        assert dec["test_B0_stuck_ON_isolation"] >= 0.99
        assert not any(t["b0_significantly_worse"] for t in dec["mcnemar_stuck_ON"].values())

```
`tests\test_baseline.py`:

```py
"""
Gate S0 and later gates: the baseline numbers must not change (decision D-REPRO-2).
Run:  pytest -m "not slow"   (fast)    or    pytest   (everything, a few minutes)
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import mirror                                              # noqa: E402
import methods                                             # noqa: E402
from b0 import b0_alarms                                   # noqa: E402


def test_mirror_matches_all_recorded_codesys_snapshots():
    total = failures = 0
    for label, fault, sensor, inject, scan, exp in mirror.CHECKS:
        got = mirror.run(fault, sensor, inject, scan, {scan})[scan]
        for name, e, g in mirror.compare_fields(exp, got):
            total += 1
            failures += (e != g)
    assert total == 63 and failures == 0


def test_methods_self_test_8_of_8():
    assert methods.self_test() == 0


def test_simulate_scans_parameter():
    assert len(methods.simulate(0, 1, 0)) == 3000
    assert len(methods.simulate(0, 1, 0, scans=1002)) == 1002


def test_healthy_3000_scans_no_alarms():
    ev = methods.simulate(0, 1, 0)
    assert methods.b1_alarms(ev) == [] and methods.b2_alarms(ev) == [] and b0_alarms(ev) == []


def test_b0_is_b2_without_two_sensor_alarms():
    for sensor in (1, 2, 3):
        for fault in (1, 2):
            for inj in (25, 137, 300, 499):
                ev = methods.simulate(fault, sensor, inj)
                a2 = methods.b2_alarms(ev)
                a0 = b0_alarms(ev)
                assert a0 == [a for a in a2 if not a[1].startswith("GAP")]
                assert all(not a[1].startswith("GAP") for a in a0)


def test_extra_snapshot_checks_script():
    r = subprocess.run([sys.executable, str(ROOT / "src" / "extra_snapshot_checks.py")],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0 and "FAIL" not in r.stdout


def test_stored_results_json_has_the_paper_numbers():
    d = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
    main = d["main_grid_120"]["correct_by_fault"]
    assert main["stuck-ON"] == {"scenarios": 60, "B1": 22, "B2": 44, "B3": 10}
    assert main["stuck-OFF"] == {"scenarios": 60, "B1": 60, "B2": 60, "B3": 60}
    every = d["every_moment_2_to_500"]["correct_by_fault"]
    assert every["stuck-ON"] == {"scenarios": 1497, "B1": 501, "B2": 1097, "B3": 201}
    assert [h["B0"] + h["B1"] + h["B2"] for h in d["healthy_runs"]] == [0, 0]


@pytest.mark.slow
def test_reproduce_paper_57_of_57():
    r = subprocess.run([sys.executable, str(ROOT / "src" / "reproduce_paper.py")],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0 and "Checks: 57   PASS: 57   FAIL: 0" in r.stdout


@pytest.mark.slow
def test_results_json_is_reproduced_byte_for_byte(tmp_path):
    before = (ROOT / "results" / "results.json").read_bytes()
    subprocess.run([sys.executable, str(ROOT / "src" / "export_results.py")], check=True, cwd=ROOT,
                   capture_output=True)
    assert (ROOT / "results" / "results.json").read_bytes() == before

```
`tests\test_noise_model.py`:

```py
"""Acceptance tests for the noise model and the tolerance-enabled algorithms (D-NOISE-1, D-NOISE-6)."""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import methods                                                     # noqa: E402
from b0 import b0_alarms                                           # noqa: E402
import noise_model as nm                                           # noqa: E402


def ideal_edges(fault, sensor, inject, scans=3000):
    ev = methods.simulate(fault, sensor, inject, scans=scans)
    return [(g, kind, s) for g, ed, _ in ev for kind, s in sorted(ed, key=methods.E.index)]


def model_edges(fault, sensor, inject, scans=3000):
    iv, _ = nm.generate_intervals(np.random.default_rng(1), 8)
    return nm.edges_from_intervals(iv, faulty=sensor if fault else None, level=fault, t_f=inject, until=scans)


def test_ideal_noise_model_reproduces_the_mirror_edges():
    for sensor in (1, 2, 3):
        for fault in (0, 1, 2):
            for inj in (2, 49, 50, 99, 100, 250, 300, 301, 450, 499, 501, 777):
                assert model_edges(fault, sensor, inj) == ideal_edges(fault, sensor, inj), (sensor, fault, inj)


def test_acceptance_tau0_gmax0_equals_baseline_alarms():
    """D-NOISE-1: with tau = 0 and no noise all baseline alarms are unchanged."""
    for sensor in (1, 2, 3):
        for fault in (0, 1, 2):
            for inj in range(25, 501, 25):
                ev = methods.simulate(fault, sensor, inj)
                edges = ideal_edges(fault, sensor, inj)
                base1 = [(a[0], a[1], a[2]) for a in methods.b1_alarms(ev)]
                base2 = methods.b2_alarms(ev)
                assert nm.b1_events(edges) == base1
                got2 = nm.b2_events(edges, 0, 0, end_scan=3000)
                assert [(a[0], a[1], a[2]) for a in got2] == [(a[0], a[1], a[3] if a[1].startswith("GAP") else a[2]) for a in base2]
                assert [nm.b2_rule_e(a) for a in got2] == [a[2] for a in base2]
                got0 = nm.b0_from_b2(got2)
                assert [(a[0], a[1]) for a in got0] == [(a[0], a[1]) for a in b0_alarms(ev)]
                if inj == 300 and fault == 0:
                    assert got2 == [] and nm.b1_events(edges) == []


def test_event_driven_equals_scan_reference_on_noisy_streams():
    rng = np.random.default_rng(7)
    cfgs = [(0.5, 0.0, 0, 0), (1.0, 0.01, 1, 10), (2.0, 0.03, 3, 50), (4.0, 0.0, 0, 0), (0.0, 0.03, 0, 0)]
    for sj, sv, d, G in cfgs:
        for tau in (0, 1, 3, 8, 20):
            iv, T0 = nm.generate_intervals(rng, 40, sj, sv, d, G)
            end = int(T0[-1] // 2)
            for sensor, level, tf in ((None, 0, 0), (1, 1, 1500), (2, 2, 1700), (3, 1, 2100), (1, 2, 1200)):
                edges = nm.edges_from_intervals(iv, faulty=sensor, level=level, t_f=tf, until=end)
                ref = nm.b2_scan_reference(edges, end, tau, G)
                fast = nm.b2_events(edges, tau, G, end_scan=end)
                assert fast == ref, (sj, sv, d, G, tau, sensor, level)
                first = nm.b2_events(edges, tau, G, end_scan=end, first_only=True)
                assert first == ref[:1]


def test_intervals_never_overlap_and_are_ordered():
    rng = np.random.default_rng(3)
    for sj, sv, d, G in [(4.0, 0.03, 3, 50), (0.0, 0.0, 0, 0), (2.0, 0.0, 3, 0)]:
        iv, _ = nm.generate_intervals(rng, 500, sj, sv, d, G)
        for k in (1, 2, 3):
            for (r1, f1), (r2, f2) in zip(iv[k], iv[k][1:]):
                assert r1 < f1 <= r2 < f2


def test_healthy_ideal_period_is_501():
    iv, T0 = nm.generate_intervals(np.random.default_rng(0), 5)
    assert list(np.diff(T0)) == [501] * 5
    assert iv[1][0] == (50, 100) and iv[2][0] == (250, 300) and iv[3][0] == (450, 500)

```
`tests\test_noise_stats.py`:

```py
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import noise_run as nr   # noqa: E402


def test_wilson_known_values():
    lo, hi = nr.wilson(0, 10000)
    assert lo == 0.0 and abs(hi - 0.000384) < 5e-6          # about 0.38 per 1000 products
    lo, hi = nr.wilson(50, 100)
    assert abs(lo - 0.4038) < 1e-3 and abs(hi - 0.5962) < 1e-3


def test_mcnemar_order_and_p():
    a = [True] * 10 + [False] * 2
    b = [False] * 10 + [True] * 2
    a_only, b_only, p = nr.mcnemar_exact(a, b)
    assert (a_only, b_only) == (10, 2)
    assert abs(p - 0.03857421875) < 1e-9                       # 2 * P(Binom(12, .5) <= 2)
    assert nr.mcnemar_exact([True, False], [True, False]) == (0, 0, 1.0)


def test_decide_flags_the_right_direction():
    n = 300
    res = {("B0", 0, 1): {"correct": np.ones(n, bool)}, ("B1", None, 1): {"correct": np.arange(n) % 3 == 0},
           ("B2", 0, 1): {"correct": np.arange(n) % 2 == 0}}
    h = [{"algo": a, "tau": t, "fa_per_1000": 0.0, "wilson_hi_per_1000": 0.4} for a in ("B0", "B2") for t in nr.TAUS]
    f = [{"algo": "B0", "tau": t, "level": "stuck-ON", "correct_rate": 1.0} for t in nr.TAUS]
    d = nr.decide(h, f, h, f, res)
    assert d["branch"] == 1 and not d["mcnemar_stuck_ON"]["B1"]["b0_significantly_worse"]
    assert d["mcnemar_stuck_ON"]["B1"]["b0_significantly_better"]

```