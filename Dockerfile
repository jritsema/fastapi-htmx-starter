FROM python:3.13-slim
WORKDIR /app

COPY ./piplock.txt .
RUN pip3 install --no-cache-dir -r piplock.txt

COPY . .

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

ENTRYPOINT ["python", "-u", "main.py"]
