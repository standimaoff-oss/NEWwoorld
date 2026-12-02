# Заготовки ассетов для Пекина (шаг 5.33+)

Здесь лежит **подготовка** к скачиванию моделей и текстур. Сами файлы в этом
репозитории не лежат: в песочнице закрыт прямой доступ к Sketchfab/Poly Haven,
поэтому скрипты нужно запустить на машине с интернетом.

## 1. Sketchfab — только некоммерческие лицензии

Ключ API **не хранится в репозитории**. Перед запуском:

```bash
export SKETCHFAB_API_KEY=ваш_ключ
# или: mkdir -p ~/.config/shopsim && chmod 700 ~/.config/shopsim
#      printf '%s' 'ваш_ключ' > ~/.config/shopsim/sketchfab_token
#      chmod 600 ~/.config/shopsim/sketchfab_token
```

Проверка без скачивания и скачивание пресета для Пекина:

```bash
python3 tools/sketchfab_fetch.py --dry-run --preset beijing
python3 tools/sketchfab_fetch.py --preset beijing --limit 24
```

Что делает скрипт:

- ищет только `downloadable` модели по запросам из `sketchfab_beijing.json`
  (фонари, львы, пайфан, крыши, хутуны, рыночные лотки, велосипеды и т. п.);
- **проверяет лицензию каждой модели по UID** через `/v3/licenses`:
  параметр `license` в поиске Sketchfab ненадёжен — в выдаче `cc-by-nc`
  попадались CC BY и Standard;
- по умолчанию пропускает только `by-nc` и `by-nc-sa`;
- **не берёт `by-nc-nd`**: игра упрощает модели, а ND запрещает
  распространять изменённые версии. Флаг `--include-nd` есть, но такие
  модели придётся использовать без изменений;
- отбрасывает модели тяжелее `--max-faces` (по умолчанию 60 000 треугольников);
- складывает результат в `assets_sources/sketchfab/<uid>/`:
  `metadata.json`, `LICENSE.txt`, распакованный glTF/GLB;
- пишет `credits.csv` — строки для `LICENSES.md`.

После скачивания модели нужно **конвертировать** в игровой `.ssm`
штатным `tools/make_models.py` (его в этом репозитории нет) и упростить
под телефон. Просто положить glTF в `assets/models` недостаточно.

## 2. Poly Haven — PBR и HDRI (CC0)

```bash
python3 tools/polyhaven_fetch.py --preset beijing
# отдельные файлы:
python3 tools/polyhaven_fetch.py --hdri aarfontein_dawn --res 2k
python3 tools/polyhaven_fetch.py --texture granite_tile --res 1k
```

Слаг-лист `polyhaven_beijing.json`:

- HDRI: `aarfontein_dawn`, `abandoned_pathway`, `abandoned_parking`, `aarfontein_dusk`;
- PBR: `red_brick_03`, `yellow_brick`, `concrete_wall_008`, `brick_4`,
  `brick_floor`, `brick_moss_001`, `granite_tile`, `marble_01`,
  `terrazzo_tiles`, `herringbone_parquet`, `wood_floor`;
- карты: Diffuse, nor_gl, rough, AO, Displacement (что есть у ассета).

Всё это CC0 1.0 — можно и в некоммерческой, и в коммерческой игре.
`credits.csv` пишется в `assets_sources/polyhaven/`.

## 3. Что важно для «красивой графики»

- PBR-карты сами по себе картинку не улучшат: их нужно подключить к
  материалам в `src/worldgen.cpp` / шейдерах. Сейчас материалы города
  в основном используют diffuse/маски, а небо, солнце и туман процедурные.
- HDRI можно использовать как skybox/окружение для отражений, но это
  отдельная правка рендера (IBL), а не замена одного файла.
- Для телефона держать 1k-карты, для ПК — 2k; normal map для OpenGL
  брать `nor_gl`, не `nor_dx`.
- Перед добавлением в игру записать каждый ассет в `LICENSES.md`
  (для CC BY-NC обязательно указать автора и ссылку).