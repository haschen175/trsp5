### запуск
1. создать виртуальное окружение:
```bash
python -m venv .venv
```

2. активировать окружение:
```bash
.venv\Scripts\activate
```

3. зависимости:
```bash
pip install -r requirements.txt
```

4. запустить приложение:
```bash
uvicorn app.main:app --reload
```

приложение будет доступно по адресу http://localhost:8000

### docker

1. собрать и запустить:
```bash
docker compose up -d --build
```

2. по адресу http://localhost:8000

## тесты

### запуск всех тестов:
```bash
pytest
```

### запуск тестов с покрытием:
```bash
pytest --cov=app tests/
```

## документация

- Swagger UI: http://localhost:8000/docs