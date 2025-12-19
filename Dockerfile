FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY app.py .

# Переменная окружения для порта
ENV PORT=5000

# Открываем порт
EXPOSE 5000

# Запускаем приложение
CMD ["python", "app.py"]