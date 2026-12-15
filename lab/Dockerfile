FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml LICENSE README.md ./
COPY tracewalk/ tracewalk/
RUN python -m pip install --no-cache-dir .
COPY lab/check.py lab/check.py
ENV PYTHONDONTWRITEBYTECODE=1
USER 65532:65532
CMD ["python", "lab/check.py"]
