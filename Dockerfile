FROM python:3.9-slim

WORKDIR /app

COPY . .

RUN pip install pandas numpy pyyaml

CMD ["python", "run.py"]