FROM python:3.9-slim-bullseye

RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN pip install --no-cache-dir ffsubsync
COPY autosubsync.py .
ENTRYPOINT ["python", "autosubsync.py"]
CMD ["/data"]