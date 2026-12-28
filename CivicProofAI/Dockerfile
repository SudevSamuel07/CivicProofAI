FROM python:3.13-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && mkdir /data && chown 10001 /data
COPY app app
COPY agentproof agentproof
COPY docs/experiment.json docs/experiment.json
COPY evaluate.py worker.py ./
USER 10001
CMD ["python","-m","uvicorn","app.main:app","--host","0.0.0.0","--no-access-log"]
