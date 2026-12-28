FROM python:3.13.18-slim

# Links the image to this repository on GitHub.
LABEL org.opencontainers.image.source=https://github.com/pedrosoares1903/proven-failover

WORKDIR /app

# Dependencies first: they rarely change, so this layer is reused when only the code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py store.py ./

# The commit this image was built from. /healthz shows it.
ARG VERSION=dev
ENV VERSION=$VERSION PYTHONUNBUFFERED=1

# Not root. A number, because Kubernetes can only check a number.
USER 10001:10001

EXPOSE 8080
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
