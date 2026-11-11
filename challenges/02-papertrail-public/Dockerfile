FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY app.py style.css /app/
RUN chmod 0555 /app && chmod 0444 /app/app.py /app/style.css
USER 10001:10001
EXPOSE 8080
CMD ["python", "-B", "/app/app.py"]
