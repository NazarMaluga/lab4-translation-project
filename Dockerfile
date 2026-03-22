FROM python:3.12-slim

WORKDIR /Maliuha

COPY requirements-gtrans3.txt /Maliuha/
RUN pip install --no-cache-dir -r requirements-gtrans3.txt

COPY . /Maliuha/

CMD ["python", "gtrans3.py"]