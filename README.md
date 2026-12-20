# hopelessnes5.github.io

Статический сайт GitHub Pages. Для просмотра достаточно открыть index.html. На сервере Python не требуется.

## Обновление каталога

Описание каждого проекта хранится в projects.json. Порядок записей задаёт порядок проектов и переходов между проектами. Поля name, category, description, language, details и links определяют имя каталога, фильтр, краткое описание, язык, подробности и дополнительные ссылки. Поле repository переопределяет адрес на GitHub. Значение null скрывает ссылку.

Из корня сайта выполните `python build.py` (Python 3.10 или новее, без зависимостей). Генератор записывает index.html и страницы проектов. Если проект убрали из списка, проверьте оставшийся каталог вручную. Генератор не удаляет файлы.

## Карты и история реконструкции

[Общий каталог](progress/index.html) содержит рабочие карты и историю коммитов Hyperlinked, OpenPrototype и Battlefield Vietnam. Доля определяется отдельно для каждого проекта. Пять архивных точек OpenPrototype по прежней методике отображаются отдельно.

Для обновления из корня сайта импортируйте нужную пару `history.json` и `map.svg` из доверенного экспорта. Укажите свои пути к рабочим копиям.

```powershell
rtk python -B tools/progress_portal.py --project hyperlinked --import-dir ../hyperlinked/docs/progress/preview/hyperlinked
rtk python -B tools/progress_portal.py --project openprototype --import-dir ../OpenPrototype/docs/progress-export/openprototype
rtk python -B tools/progress_portal.py --project bfv --import-dir 'O:/BfVietnam reversed/docs/progress-export/bfv'
```

Для прямого чтения локального Git и рабочего реестра замените `--import-dir` на `--repo` с путём к корню проекта. Команда обновляет каталог `progress/` без запуска сборщика сайта. Сохраните маркер `progress/progress-portal-v1.txt`. Страница `OpenPrototype/history.html` обновляется независимо.

## История OpenPrototype

Постоянный адрес страницы — [/OpenPrototype/history.html](https://hopelessnes5.github.io/OpenPrototype/history.html).

Для пересчёта данных и обновления страницы из корня соседнего репозитория OpenPrototype выполните

```sh
python tools/progress_history.py --publish-dir ../hopelessnes5.github.io/OpenPrototype --site-builder ../hopelessnes5.github.io/build.py
```

Параметр `--site-builder` указывает генератор сайта. Без него `--publish-dir` скопирует в сайт исходный HTML без оформления и навигации.

Если данные уже рассчитаны, из корня сайта выполните `python build.py --history-html ../OpenPrototype/docs/history.html`. При другом расположении OpenPrototype укажите путь к его docs/history.html.

Команда обновляет только OpenPrototype/history.html. Она читает таблицы реестра и архива из исходной публикации OpenPrototype. Пунктир показывает архивные значения, сплошная линия — данные по реестру, прирост считается внутри каждого ряда. Файлы history.json и progress.svg остаются в OpenPrototype.

После генерации проверьте изменения и включите обновлённые HTML-страницы в коммит вместе с исходниками.
