FROM python:3.12-slim

WORKDIR /code

# psycopg2-binary já traz os binários, então não precisamos do libpq-dev.
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
