FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 SQLITE_PATH=/data/db.sqlite3
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home app && mkdir /data /app/staticfiles && chown app /data /app/staticfiles
USER app
EXPOSE 8000
# SECRET_KEY를 지정하지 않으면 처음 실행할 때 만들어 /data에 보관한다.
# 저장 잠금이 프로세스 하나를 기준으로 하므로 worker는 1개만 둔다. (movies/services/movies.py)
CMD ["sh", "-c", "\
  [ -s /data/secret ] || python -c 'import secrets; print(secrets.token_urlsafe(50))' > /data/secret; \
  export SECRET_KEY=\"${SECRET_KEY:-$(cat /data/secret)}\" DEBUG=False; \
  python manage.py migrate --noinput && python manage.py collectstatic --noinput -v0 && python manage.py seed_demo && \
  exec gunicorn mypjt.wsgi --bind 0.0.0.0:8000 --workers 1 --threads 16 --timeout 90"]
