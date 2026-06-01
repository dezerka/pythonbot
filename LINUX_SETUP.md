# Запуск Discord Бота на Linux

## Варіант 1: Shell Скрипт (Найпростіший)

### Підготовка
1. Переконайтесь, що у вас установлені `python3` і `python3-pip`:
   ```bash
   sudo apt-get update
   sudo apt-get install python3 python3-pip python3-venv
   ```

2. Клонуйте проект на ваш Linux сервер
3. Створіть `.env` файл з вашим Discord токеном:
   ```bash
   echo "DISCORD_TOKEN=ваш_токен_тут" > .env
   ```

### Запуск
```bash
chmod +x run_bot.sh
./run_bot.sh
```

Скрипт автоматично:
- Перевірить наявність Python
- Перевірить наявність .env файлу
- Створить віртуальне середовище
- Встановить залежності
- Запустить бота

---

## Варіант 2: Systemd Сервіс (Автоматичний запуск)

Цей варіант дозволяє боту запускатися автоматично при перезавантаженні сервера.

### Підготовка
1. Встановіть залежності:
   ```bash
   sudo apt-get update
   sudo apt-get install python3 python3-pip python3-venv
   ```

2. Скопіюйте проект в домашню директорію:
   ```bash
   cp -r pythonbot ~/pythonbot
   cd ~/pythonbot
   ```

3. Створіть `venv` і встановіть залежності:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. Створіть `.env` файл:
   ```bash
   echo "DISCORD_TOKEN=ваш_токен_тут" > .env
   ```

5. Скопіюйте service файл (замініть `username` на ваше ім'я користувача):
   ```bash
   sudo cp discord-bot.service /etc/systemd/system/discord-bot@username.service
   ```

6. Відредагуйте paths у файлі (замініть `/home/%i/pythonbot`):
   ```bash
   sudo nano /etc/systemd/system/discord-bot@username.service
   ```

### Запуск
```bash
# Перезавантажити systemd конфіг
sudo systemctl daemon-reload

# Запустити сервіс
sudo systemctl start discord-bot@username.service

# Включити автоматичний запуск при перезавантаженні
sudo systemctl enable discord-bot@username.service

# Перевірити статус
sudo systemctl status discord-bot@username.service

# Переглянути логи
journalctl -u discord-bot@username.service -f
```

---

## Варіант 3: Docker (Найбільш портативний)

```bash
# Збудувати образ
docker build -t my-discord-bot .

# Запустити контейнер
docker run -d \
  --name discord-bot \
  -e DISCORD_TOKEN=ваш_токен_тут \
  my-discord-bot

# Переглянути логи
docker logs -f discord-bot
```

---

## Корисні команди

### Перевірка статусу бота
```bash
# Для shell скрипту
ps aux | grep discordbot.py

# Для systemd сервісу
sudo systemctl status discord-bot@username.service
```

### Зупинка бота
```bash
# Shell скрипт - натисніть Ctrl+C

# Systemd сервіс
sudo systemctl stop discord-bot@username.service
```

### Перезапуск бота
```bash
# Systemd сервіс
sudo systemctl restart discord-bot@username.service
```

### Переглянути реальні логи
```bash
# Systemd
journalctl -u discord-bot@username.service -n 50 -f

# Прямо в консоль (shell скрипт)
# Логи будуть видні в консолі під час запуску
```

---

## Рекомендації

- **Для розробки**: використовуйте `run_bot.sh`
- **Для продакшену**: використовуйте systemd сервіс або Docker
- **Переконайтесь**, що `.env` файл має правильні дозволи:
  ```bash
  chmod 600 .env
  ```

- **Для безпеки** не публікуйте ваш токен в git. Переконайтесь, що `.gitignore` містить `.env`
