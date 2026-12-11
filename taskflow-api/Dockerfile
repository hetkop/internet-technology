FROM python:3.12-slim

WORKDIR /srv/taskflow
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt /tmp/taskflow-requirements.txt
RUN python -m pip install --no-cache-dir -r /tmp/taskflow-requirements.txt

COPY . .
EXPOSE 8000
ENTRYPOINT ["sh", "/srv/taskflow/start.sh"]
