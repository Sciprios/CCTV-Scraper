FROM python:3-slim

RUN mkdir src
WORKDIR /src

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY ./main.py ./main.py
COPY ./camera_sites.json ./camera_sites.json

CMD ["python", "main.py", "", ""]