FROM python:3.12-alpine

WORKDIR /app

COPY requirements.txt .

RUN apk add --no-cache curl && pip install --no-cache-dir -r requirements.txt

COPY app.py .

ENV DATA_FILE=/data/counter.txt

EXPOSE 8080

CMD ["python", "app.py"]
