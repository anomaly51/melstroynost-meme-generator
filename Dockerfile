FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && \
  apt-get install -y ffmpeg imagemagick fonts-liberation fonts-dejavu && \
  rm -rf /var/lib/apt/lists/*

RUN find /etc -name "policy.xml" -type f -exec sed -i '/@\*/d' {} + || true

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY assets/ /app/assets/
COPY src/ /app/src/

ENV PYTHONPATH=/app

CMD ["python", "src/main.py"]
