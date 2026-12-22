# T-207 · First gap and prior wearer motion

At the second click, how well does the first annotated interval classify the tag wearer's **preceding** vertical motion? With the [W02 release guard](../dive.py#L37-L47) the first gap gets **939/1,275** marks right, against 686 for training majority and 801 for full duration. With sw133a included and shared names blocked, duration wins 830 to 795. The comparison is exploratory. [Review](https://github.com/DenisSergeevitch/whales2human/pull/207) · [Artifact audit](../../SOURCES.md#s207r-artifact-audit) · [Related W02](../../discoveries/dive.md) · [Русская версия](#русская-версия).

## English methods

### Replay

Run from the repository root in a clean Python 3.12 environment. The [script](replay.py) downloads the original tables and pressure files into memory and checks their SHA-256 hashes before parsing.

```sh
python -m pip install numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 requests==2.34.2
python -I experiments/translator/replay.py
```

For offline use, add `--local DIR`. Put `sperm-whale-dialogues.csv`, `dswp-2014-2016-retagged-maor-2025.csv` and the [22 original MAT files](sensors.sha256) in one directory outside the repository. No audio, derived tables or model weights are needed.

### Selection and motion labels

1. Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) has 1,394 role-1 marks out of 3,840. Use it for the count and clock audit. The analysis uses Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), with 1,423 `Focal == 1` marks out of 3,933. Relative to S01, sw103a gains 47 marks and sw061b, sw078a, sw078b, sw085a, sw090b and sw133b lose 6, 1, 5, 4, 1 and 1 respectively. This compares counts by tag.
2. Within each date, compare each pair of tags across **all** marks before filtering by role. Require equal click counts and a difference below 2 ms for every corresponding interval. Fill missing ICI fields with zero. Keep a match only when each side has exactly one candidate on the other tag. If both wearers are credited, exclude both marks. The 46 possible conflicts comprise 8 pairs on sw090, 3 on sw091 and 35 on sw119. The script prints all 92 IDs. Similar rhythms can create false matches, and the uniqueness filter can miss duplicates. This does not resolve source direction.
3. Set aside 31 sw133a focal marks in the original comparison. Sorting by onset gives the same sequence of recording IDs across 52 rows, but S01 times are 7,446.3355 seconds later than S19A. No sw133b mark is labelled focal in S19A. This leaves **1,423 − 92 − 31 = 1,300** marks on 21 tags across 13 dates, with 15 name labels including UNID. Restore sw133a on its S19A clock as a sensitivity check.
4. Use pressure from Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture). Take the latest available sample at each 10 Hz grid point, including for 12.5 Hz files. Replace the first sample with the second and take a trailing five-sample median. For `i = floor(10 × TsTo)`, use `(p[i−10] − p[i−60]) / 5` in m/s. Above 0.5 means descent (428), below −0.5 ascent (161), otherwise little vertical change (711). All selected marks have sufficient history and a positive first gap.

### Original comparison

Hold out one whole date at a time, keeping all its tags together. In this release the first five characters of Tag identify the date. On training dates only, fit separate cutoff pairs for first gap and duration by maximizing the mean of the three class recalls. Break ties in ascending grid order. The gap grids span 50–290 and 300–490 ms in 10 ms steps. The duration grids span 100–700 ms in 25 ms steps and 800–1,750 ms in 50 ms steps. Predict descent below the lower bound, ascent above the upper bound and little vertical change otherwise. Majority uses the most frequent training class. Duration becomes available only at the end of the coda.

| Selection | Dates | N | Train majority | First gap | Full duration | Fixed 230/450 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 13 | 1300 | 711 | **951** | 879 | 955 |
| Add sw133a on S19A clock | 14 | 1331 | 711 | **982** | 919 | 986 |
| Same 14, remove training dates sharing any test name | 14 | 1331 | 434 | 807 | **848** | 986 |
| Same 14, drop all three conflict dates | 11 | 1018 | 546 | 613 | **642** | 724 |

**Why 951 versus 955?** Only sw061 (2 March 2015) changes the fitted lower cutoff from 230 to 220 ms. The fixed rule corrects IDs 5163, 5164, 6111, 6112 and 6113, and adds an error on 5398. That gives four additional hits. The fixed score is descriptive. The [earlier](https://github.com/neurogen-dev/whales2human/commit/7e48678ff08351c99a5d9787260fdf9df35a1dcc) 998/1300 also used eventual click count after inspection and is withdrawn as held-out evidence.

The gap beats training majority on 10/13 dates, gaining 36.67 percentage points with dates weighted equally. Flipping the signs of the 13 paired accuracy differences over all 8,192 combinations gives a two-sided p = 0.0071 under independent symmetric differences. On sw085 it loses 155 to 177 out of 199. On sw103 it gets only 12/47 correct. The script prints all folds and cutoffs.

### Possible tag release

For movement interpretation, keep onsets strictly before the [W02 flag](../dive.py#L37-L47) minus 30 seconds on the nine flagged tags. This removes 25 marks, all on sw106a. One falls within the buffer and 24 at or after 30,655 s. The actual release time is uncertain. This leaves 428 descents, 161 ascents and 686 cases of little vertical change. Refit each fold after each exclusion. This can change more predictions than the number of deleted rows.

| Selection | Dates | N | Train majority | First gap | Full duration | Fixed 230/450 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W02 guard | 13 | 1275 | 686 | **939** | 801 | 943 |
| Guard + sw133a | 14 | 1306 | 686 | **970** | 901 | 974 |
| Guard + sw133a, block shared names | 14 | 1306 | 409 | 795 | **830** | 974 |
| Same 14 guarded dates, omit ten more marks | 14 | 1296 | 686 | **960** | 891 | 964 |
| Same 1296, block shared names | 14 | 1296 | 409 | 785 | **820** | 964 |
| Original without sw106 | 12 | 1215 | 659 | **888** | 821 | 894 |

Five more possible dual credits emerged on inspection. They have similar intervals and consistent onset offsets near 2,000.24 s on sw091 (7565/7656, 7567/7658, 7568/7659) and 1,870.17 s on sw119 (8525/8619, 8527/8621). This manual sensitivity list may be incomplete.

With the guard, the gap beats majority on 10/13 dates (+38.68 points, p = 0.00488) and duration on 7/13 (+10.69 points, p = 0.02344). Adding sw133a and blocking shared names, the gap beats duration on 4/14 dates (+2.44 points averaging dates, p = 0.45898) and gets 35 fewer marks right overall.

### Limits

An observation is an annotation. The number of independent encounters is unknown. All [dates](../README.md#which-recordings-count) had been examined. Repeated animals, unequal activity and retrospective choices limit inference. The sign flips are descriptive and unadjusted for multiple comparisons. Name blocking drops entire training dates sharing any test name and groups UNID together. The training majority changes across folds. Always predicting little vertical change gives 711/1331 in the expanded original sample.

The first gap may track a familiar coda type, overall pace or animal-specific behavior. Full duration wins in the expanded name-blocked comparison. The gap is an early correlate of existing movement. We have no evidence here of a listener's response, a future action or a translation. Earlier shuffled ATWOOD clip folds were within-session only. Duration, padding and background can leak state, and the supervised encoder had seen its evaluation clips. See the [artifact and rights audit](../../SOURCES.md#s207r-artifact-audit).

## Русская версия

### Первая пауза и предшествующее движение носителя метки

При втором щелчке измеряем первую паузу в разметке. По ней оцениваем, в каком направлении носитель метки **уже двигался до начала коды**. Единица счёта — аннотация. До проверки времени отделения за 13 дат получено 1 300 наблюдений с 21 метки и 15 обозначениями носителей, включая UNID. Одни и те же животные встречаются многократно. Число независимых встреч неизвестно. Адресат и его реакция не измерялись.

### Как повторить

Из корня репозитория в чистом окружении Python 3.12 выполните две команды. Нужен доступ к GitHub и Mendeley Data. Данные обрабатываются в памяти.

```sh
python -m pip install numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 requests==2.34.2
python -I experiments/translator/replay.py
```

[Скрипт](replay.py) проверяет SHA-256 перед чтением. Для автономного повтора сохраните вне репозитория в одной папке две исходные таблицы [S01](../../SOURCES.md#s01-dominica-dialogues) (`sperm-whale-dialogues.csv`) и [S19A](../../SOURCES.md#s19a-retagged-deployment) (`dswp-2014-2016-retagged-maor-2025.csv`), а также [22 исходных MAT](sensors.sha256) из [S06 v2](../../SOURCES.md#s06-depth-and-posture). Передайте путь к папке через `--local`. В этом режиме программа не обращается к сети. Модели, аудио и производные CSV для повтора не нужны.

### Отбор

1. У Sharma и соавторов (S01) 1 394 строки с `Whale == 1` из 3 840. В расчёте используются разметка и часы Assayag и соавторов (S19A), 1 423 строки с `Focal == 1` из 3 933. Разность по меткам для S19A относительно S01 составляет +47 на sw103a и −6, −1, −5, −4, −1, −1 на sw061b, sw078a, sw078b, sw085a, sw090b, sw133b соответственно. Это сверка численности по меткам. Построчное равенство таблиц не предполагается.
2. До отбора ролей для каждой пары меток одной даты ищем взаимно однозначные совпадения с равным числом щелчков и максимальным различием одноимённых пауз <2 мс. Пустые ICI заполняются нулями. Когда обе записи приписывают сигнал своему носителю, исключаем обе. Получено 8 таких пар на sw090, 3 на sw091 и 35 на sw119. Программа печатает все 92 исключённых номера. Сходство ритма может объединить разные сигналы или пропустить дубли. Это фильтр конфликтов, без установления истинного источника по направлению звука.
3. В исходном расчёте исключена sw133a. Для 52 строк при сортировке по началу совпадает последовательность REC, но время S01 позже S19A примерно на 7 446,3355 с. На sw133a 31 фокальная запись, на sw133b в S19A ни одной. Итого 1 423 − 92 − 31 = **1 300**. В дополнительном расчёте используем шкалу S19A для sw133a. Это ранее доступные записи той же программы наблюдений. [Ранее обсуждавшаяся проверка часов](../../theories/failed/recipient-pace.md#may-12-clock-check).
4. По глубине Jacobs и соавторов (S06) берём предшествующий отсчёт на сетке 10 Гц, включая исходные 12,5 Гц. Заменяем первый отсчёт вторым и применяем скользящую медиану последних пяти значений. При `i = floor(10 × TsTo)` оцениваем скорость как `(p[i−10] − p[i−60]) / 5`. Выше 0,5 м/с — спуск (428), ниже −0,5 — подъём (161), между ними включительно — малая вертикальная скорость (711). Горизонтальная скорость неизвестна. Все отобранные строки имеют историю и положительную первую паузу.

5. Для интерпретации движения применяем [правило W02](../dive.py#L37-L47) отдельно от исходного воспроизведения. На девяти метках с флагами оставляем начала строго раньше предполагаемого отделения минус 30 с. Исключаются 25 строк sw106a, одна в защитном интервале и 24 с момента флага 30 655 с. Граница по времени записи 30 625 с. Носитель мог отделиться от прибора и в другое время. Из оставшихся 1 275 строк 428 относятся к спуску, 161 к подъёму и 686 к малой скорости.

### Сравнения

Все метки одной даты удерживаются вместе. В этой версии первые пять символов Tag однозначно задают дату. На остальных датах отдельно для первой паузы и для полной длительности максимизируем среднюю полноту трёх классов. При равенстве берём первую пару в порядке возрастания. Границы для паузы в мс — 50–290 и 300–490 с шагом 10. Для длительности — 100–700 с шагом 25 и 800–1 750 с шагом 50. Ниже нижней границы прогнозируем спуск, выше верхней подъём, иначе малую скорость. Полная длительность доступна только по окончании коды. Все даты ранее изучались, включая [уже использованные тестовые даты](../README.md#which-recordings-count).

| Selection | Dates | N | Train majority | First gap | Full duration | Fixed 230/450 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 13 | 1300 | 711 | **951** | 879 | 955 |
| Add sw133a on S19A clock | 14 | 1331 | 711 | **982** | 919 | 986 |
| Same 14, remove training dates sharing any test name | 14 | 1331 | 434 | 807 | **848** | 986 |
| Same 14, drop all three conflict dates | 11 | 1018 | 546 | 613 | **642** | 724 |
| W02 guard | 13 | 1275 | 686 | **939** | 801 | 943 |
| Guard + sw133a | 14 | 1306 | 686 | **970** | 901 | 974 |
| Guard + sw133a, block shared names | 14 | 1306 | 409 | 795 | **830** | 974 |
| Same 14 guarded dates, omit ten more marks | 14 | 1296 | 686 | **960** | 891 | 964 |
| Same 1296, block shared names | 14 | 1296 | 409 | 785 | **820** | 964 |
| Original without sw106 | 12 | 1215 | 659 | **888** | 821 | 894 |

В каждой строке заново подбираем пороги на тренировочных датах. Поэтому после удаления 25 строк число верных прогнозов может измениться более чем на 25. В отдельной проверке на 14 датах дополнительно убираем пять спорных пар codaNUM2018, замеченных при просмотре. Это 7565/7656, 7567/7658, 7568/7659 на sw091 и 8525/8619, 8527/8621 на sw119. Обе стороны имеют Focal = 1, близкие паузы и устойчивую разность местных времён (около 2 000,24 и 1 870,17 с соответственно). Основной фильтр требует единственности и пропускает их. Этот ручной список не гарантирует обнаружения всех конфликтов.

После ограничения W02 на 13 датах выигрыш относительно большинства при равном весе дат составляет 38,68 п. п. (10/13, p = 0,00488), относительно длительности 10,69 п. п. (7/13, p = 0,02344). При добавлении sw133a и разделении по именам выигрыш относительно длительности при равном весе дат составляет 2,44 п. п. (4/14, p = 0,45898), а при равном весе записей верных ответов на 35 меньше. Перестановочные оценки описательные, без поправки на перебор вариантов.

**Почему разница в четыре.** Только для 2 марта 2015 года (sw061) первая граница при переобучении становится 220 вместо 230 мс. Меняются шесть прогнозов. Фиксированная граница исправляет 5163, 5164, 6111, 6112, 6113 и добавляет ошибку на 5398. Чистая разница +4. Прежние 998/1300 дополнительно использовали число щелчков после просмотра данных. Эту оценку снимаем с рассмотрения как проверку по датам.

При одинаковом весе дат преимущество над большинством в исходном расчёте составляет 36,67 процентного пункта, 10 из 13 дат в пользу паузы. Двусторонняя перестановка знаков 13 парных разностей по всем 8 192 комбинациям даёт p = 0,0071 при предположении симметрии и независимости по датам. Повторные животные и выбор анализа после просмотра ограничивают интерпретацию. На sw085 пауза даёт 155/199 против 177/199 по большинству. На sw103 верны лишь 12/47. Программа печатает все разбиения, пороги и числа верных прогнозов.

В проверке по именам убираем целые даты с общим именем, считая UNID одной группой. Большинство обучающей части меняется. Постоянная малая скорость даёт 711/1331. В этой проверке полная длительность выигрывает у первой паузы. Темп, длительность, состояние и особенности животного остаются конкурирующими объяснениями. Связь со скоростью до сигнала не доказывает предсказание следующего действия, реакцию слушателя или значение сигнала.

[Прежняя версия](https://github.com/neurogen-dev/whales2human/blob/7e48678ff08351c99a5d9787260fdf9df35a1dcc/experiments/translator/README.md) сохранена для истории. Перемешивание клипов одной сессии ATWOOD оставляет подсказки в длине записи и фоне. Оценки AST относятся только к этой сессии. Источники и ограничения на распространение указаны в [реестре](../../SOURCES.md#s207r-artifact-audit).
