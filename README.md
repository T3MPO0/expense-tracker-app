# Запуск трекера расходов

1. Запустите Docker Desktop и дождитесь запуска движка.
2. В терминале из папки проекта выполните `git switch overing`, затем `docker compose up --build -d`.
3. Откройте [трекер расходов](http://localhost:8000) и добавьте расход. Для просмотра состояния контейнеров выполните `docker compose ps`, для просмотра журнала приложения — `docker compose logs app`.

## Подключение из pgAdmin на компьютере

В pgAdmin выберите **Servers → Register → Server**. На вкладке **General** введите имя «Трекер». На вкладке **Connection** укажите хост `127.0.0.1`, порт `5433`, базу **Maintenance database** `expenses`, пользователя `tracker` и пароль `tracker`. Нажмите **Save**.

Расходы находятся в **Databases → expenses → Schemas → public → Tables → expenses**. Чтобы увидеть записи, нажмите правой кнопкой на таблицу и выберите **View/Edit Data → All Rows**. В столбце `kopeyki` сумма хранится в копейках.

PostgreSQL сохраняет расходы в томе Docker. Redis кэширует сводку на 60 секунд. После изменения расходов приложение использует новый ключ кэша.

Для остановки выполните `docker compose down`. При следующем запуске командой `docker compose up -d` сохранённые расходы снова появятся.
