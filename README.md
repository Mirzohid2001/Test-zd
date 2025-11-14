# Система аутентификации и прав

Проект показывает, как собрать собственный backend со сессиями на токенах и гибкой матрицей прав, не полагаясь на готовые решения Django. Все запросы, кроме регистрации и логина, требуют заголовок `Authorization: Token <ключ>`.

## Что есть
- регистрация, вход/выход, смена пароля, управление профилем
- история всех токенов, автоматический отзыв при выходе и смене пароля
- роли `user` и `admin`, ресурсы (`user_profile`, `access_rules`, `business_objects`, `blog_posts`) и правила `action` для каждой пары
- CRUD по постам блога: пользователь видит опубликованные записи и свои черновики, админ управляет всем
- дополнительный mock-ресурс `/objects/` и административные ручки для ролей/ресурсов/прав
- Django Admin подключён для ручной проверки данных

## Основные эндпоинты
- Аутентификация: `POST /api/auth/register/`, `POST /api/auth/login/`, `POST /api/auth/logout/`, `POST /api/auth/password/`, `GET /api/auth/tokens/`
- Профиль: `GET/PUT/PATCH/DELETE /api/profile/`
- Управление доступом (админ): `GET /api/access/roles/`, `GET /api/access/resources/`, `GET/POST /api/access/rules/`, `GET/PUT/PATCH/DELETE /api/access/rules/<id>/`, `POST /api/access/rules/bulk/`, `POST /api/access/users/<user_id>/roles/`
- Бизнес-ресурс: `GET /objects/`
- Блог: `GET/POST /posts/`, `GET/PUT/PATCH/DELETE /posts/<id>/`

## Как запустить
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

После запуска сервера доступна документация API:
- Swagger UI: `http://localhost:8000/swagger/`
- ReDoc: `http://localhost:8000/redoc/`
- JSON схема: `http://localhost:8000/swagger.json`
- YAML схема: `http://localhost:8000/swagger.yaml`

## Проверка
```bash
python manage.py test accounts blog
```

Тесты покрывают регистрацию, логин/логаут, статусы 401/403, а также полный CRUD постов с учётом ролей.