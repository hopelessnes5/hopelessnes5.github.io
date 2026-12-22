# hopelessnes5.github.io

Статический сайт GitHub Pages. Для просмотра достаточно открыть index.html. На сервере Python не требуется.

## Обновление каталога

Описание каждого проекта хранится в projects.json. Порядок записей задаёт порядок проектов и переходов между проектами. Поля name, category, description, language, details и links определяют имя каталога, фильтр, краткое описание, язык, подробности и дополнительные ссылки. Поле repository переопределяет адрес на GitHub. Значение null скрывает ссылку.

Из корня сайта выполните `python build.py` (Python 3.10 или новее, без зависимостей). Генератор записывает index.html и страницы проектов. Если проект убрали из списка, проверьте оставшийся каталог вручную. Генератор не удаляет файлы.

## Прогресс реконструкции

[Карты и история](progress/index.html) объединяют OpenPrototype, Hyperlinked и Battlefield Vietnam. Проекты перечисляют входные реестры в `tools/coverage/measure.py`. Подсчёт функций ведёт общий `reconstruction.py`. Файлы `dashboard.py`, `history.py` и `reconstruction.py` одинаковы во всех трёх проектах. Изменения общего генератора переносите вместе. При импорте сайт сверяет версии этих трёх файлов.

В корне каждого проекта обновите данные командой `rtk python -B tools/coverage/dashboard.py`. В BFV запускайте её через `rtk proxy powershell -NoProfile -File ./run-work.ps1 python -B tools/coverage/dashboard.py`. Нужны Python 3.10+ и полная история Git. Ключ `--check` позволяет обнаружить устаревшие файлы. Карта отражает рабочую копию, таблица и графики — коммиты по дням UTC. Коммиты только с файлами из `docs/coverage/` пропускаются.

Из корня сайта импортируйте все три каталога `docs/coverage` из доверенных рабочих копий. Сайт копирует готовые SVG, JSON и HTML без запуска кода этих проектов.

```powershell
rtk python -B build.py --sync ../OpenPrototype ../hyperlinked "O:/BfVietnam reversed"
```

Команда без `--sync` пересобирает каталог из локальных файлов сайта. Для просмотра откройте `progress/index.html`. Постоянные адреса страниц — `progress/openprototype/history.html`, `progress/hyperlinked/history.html` и `progress/bfv/history.html`. Старая закладка `OpenPrototype/history.html` ведёт к новой странице.
