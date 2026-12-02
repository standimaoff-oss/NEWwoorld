# Релиз: почему здесь пока нет playable ZIP и APK

В репозитории `NEWwoorld` лежат только:

- `ShopSim.exe` — версия **0.5.31** (проверено по строке версии внутри PE);
- `ShopSim_lowspec.bat`;
- `README.md`, `PLAN.md`, `LICENSES.md`;
- `beijing_plan.png` — схема Пекина с отметками готовности.

**Исходников (`src/`, `CMakeLists.txt`, `third_party/`), ресурсов (`assets/`),
скриптов (`tools/`) и Android-проекта (`android/`) здесь нет.**

`ShopSim.exe` ссылается на внешние `assets/city.txt`, `assets/items.txt`,
модели и текстуры; встроенного архива ресурсов в exe нет (проверено: нет
ZIP/7z/RAR-сигнатур, секции PE обычные). Поэтому:

- запустить и протестировать игру в этой песочнице нельзя (нет `assets`,
  нет Windows/wine, нет телефона/эмулятора);
- собрать `.exe` заново и прогнать автотесты нельзя — нет исходников;
- собрать `.apk` нельзя — нет `android/build_apk.sh`, NDK и исходников;
- положить в ZIP «всё для игры» нельзя — не хватает `assets`.

## Что нужно прислать/добавить в репозиторий

```
CMakeLists.txt  cmake/  src/  third_party/  assets/  tools/  android/
```

После этого сборка по README:

```bash
# Windows .exe (кросс-сборка)
cmake -S . -B build-win -DCMAKE_TOOLCHAIN_FILE=cmake/mingw-w64.cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build-win -j

# Android .apk (нужны NDK r26+, build-tools 34, android.jar 34, JDK 17+)
ANDROID_NDK=... BUILD_TOOLS=... ANDROID_JAR=... JAVA_HOME=... \
  android/build_apk.sh build/android ShopSim.apk
```

Проверки перед релизом (из README/PLAN):

```bash
python3 tools/check_shaders.py          # GL 3.3 + GLES 3.0
./ShopSim --shoptest                    # входы в 56 помещений
./ShopSim --halltest 1                  # подъезды/лифты
./ShopSim --jobtest                     # подработка
./ShopSim --trafficsim 600              # движение
./ShopSim --bjtest                      # Пекин: проходимость
./ShopSim --bertest                     # Берлин: проходимость и билет
./ShopSim --airtest                     # аэропорт
./ShopSim --bankwalk                    # банк
./ShopSim --tilltest                    # касса
```

## Что лежит в ZIP рядом

`ShopSim_0.5.31_exe_docs.zip` — это **не игровой релиз**, а аккуратный
пакет того, что реально есть: exe, bat, документация, план Пекина и
заготовки скриптов ассетов. Внутрь вложен `ПРОЧТИ.txt` с тем же
предупреждением. Для игры нужна папка `assets` из полной рабочей сборки.