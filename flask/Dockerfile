FROM python:3.11-slim
RUN apt-get update -y && apt-get install -y gcc build-essential python3-dev
ENV APP=/app
RUN mkdir $APP
WORKDIR $APP
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uwsgi", "app.ini"]