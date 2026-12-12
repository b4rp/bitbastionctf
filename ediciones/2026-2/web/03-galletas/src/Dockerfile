FROM python:3.12-slim
RUN pip install --no-cache-dir "flask==3.1.*" "gunicorn==23.*" && useradd -r -u 1001 ctf
WORKDIR /app
COPY app.py hardening.py marco.py ./
COPY tema ./tema
USER ctf
EXPOSE 8000
CMD ["gunicorn", "-b", "0.0.0.0:8000", "-w", "2", "--threads", "4", "--timeout", "15", "--keep-alive", "5", "--max-requests", "5000", "--limit-request-line", "2048", "--limit-request-fields", "30", "--limit-request-field_size", "4094", "--worker-tmp-dir", "/tmp", "app:app"]
