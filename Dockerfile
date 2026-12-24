# The box in which the service travels: the same Python and the same packages everywhere
FROM python:3.12-slim
WORKDIR /service
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=10000
CMD exec uvicorn app:app --host 0.0.0.0 --port $PORT
