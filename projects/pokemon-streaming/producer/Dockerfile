FROM docker.io/library/python:3.12-slim
WORKDIR /app
COPY producer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY producer/producer.py .
COPY data/pokemon_dataset.csv data/pokemon_dataset.csv
ENV DATA_PATH=/app/data/pokemon_dataset.csv PYTHONUNBUFFERED=1
CMD ["python", "producer.py"]
