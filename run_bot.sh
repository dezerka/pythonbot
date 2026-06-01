#!/bin/bash

# Discord Bot Startup Script for Linux
# Скрипт для запуску Discord бота на Linux

set -e

# Кольори для виводу
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}═══════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  Discord Bot - Linux Startup Script${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════${NC}\n"

# Перевірка Python
echo -e "${YELLOW}[1/5]${NC} Перевірка Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Помилка: Python3 не встановлен!${NC}"
    echo "Установите Python3: sudo apt-get install python3 python3-pip python3-venv"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo -e "${GREEN}✓${NC} $PYTHON_VERSION знайдено"

# Перевірка .env файлу
echo -e "\n${YELLOW}[2/5]${NC} Перевірка .env файлу..."
if [ ! -f ".env" ]; then
    echo -e "${RED}Помилка: .env файл не знайдено!${NC}"
    echo "Будь ласка, створіть .env файл з вашим Discord токеном:"
    echo "  DISCORD_TOKEN=ваш_токен_тут"
    exit 1
fi
echo -e "${GREEN}✓${NC} .env файл знайдено"

# Створення/активація віртуального середовища
echo -e "\n${YELLOW}[3/5]${NC} Налаштування віртуального середовища..."
if [ ! -d "venv" ]; then
    echo "  Створення нового віртуального середовища..."
    python3 -m venv venv
fi
source venv/bin/activate
echo -e "${GREEN}✓${NC} Віртуальне середовище активовано"

# Встановлення залежностей
echo -e "\n${YELLOW}[4/5]${NC} Встановлення залежностей..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓${NC} Залежності встановлені"

# Запуск бота
echo -e "\n${YELLOW}[5/5]${NC} Запуск бота...\n"
echo -e "${GREEN}═══════════════════════════════════════════════════${NC}\n"
python discordbot.py
