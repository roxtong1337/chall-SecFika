FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY app.py index.html style.css /app/
COPY flag.txt /opt/ctf/flag_cmd.txt
RUN chmod 0444 /opt/ctf/flag_cmd.txt && chmod 0555 /app && chmod 0444 /app/*
USER 10001:10001
EXPOSE 8080
CMD ["python", "-B", "/app/app.py"]
