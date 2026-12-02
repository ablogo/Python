FROM python:3.14-slim

WORKDIR /app

COPY main.py ./
COPY requirements.txt ./
COPY ./src ./src

RUN pip install --no-cache-dir --upgrade -r /app/requirements.txt

CMD [ "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "7014" ]