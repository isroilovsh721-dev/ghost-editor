# docker build -t hisobchi hisobchi && docker run -d --restart always --env-file .env -v hisobchi-data:/data hisobchi
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py ./
ENV HISOBCHI_DB=/data/hisob.db PYTHONUNBUFFERED=1
VOLUME /data
CMD ["python", "bot.py"]
