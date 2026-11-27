FROM python:3.12-slim

WORKDIR /app
COPY gateway/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY dashboard/db/schema.sql /app/schema.sql
COPY gateway/gateway.py /app/gateway.py

ENV SCHEMA_PATH=/app/schema.sql
ENV DB_PATH=/data/gateway.db
EXPOSE 8000

CMD ["python", "-u", "/app/gateway.py"]
