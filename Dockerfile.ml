# EquiDados · Machine Learning I e Projeto 3: imagens do dashboard de ML e dos notebooks. Sem banco, sem segredos.
#   docker build -f Dockerfile.ml --target dashboard -t equidados-ml-dashboard .   ->  http://localhost:8501
#   docker build -f Dockerfile.ml --target notebooks -t equidados-ml-notebooks .   ->  http://localhost:8888
# O jeito mais facil e o docker-compose.yml (sobe o MLflow, o dashboard e os notebooks juntos).
FROM python:3.13-slim AS base
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt requirements-ml.txt requirements-notebooks.txt ./


# ---------------------------------------------------------------- dashboard (Streamlit, le data/ml)
FROM base AS dashboard
RUN pip install -r requirements.txt
COPY app_ml app_ml
COPY data/ml data/ml
RUN useradd --create-home --uid 10001 app && chown -R app:app /app
USER app
ENV STREAMLIT_SERVER_HEADLESS=true STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health')"
CMD ["streamlit", "run", "app_ml/dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]


# ---------------------------------------------------------------- notebooks (JupyterLab, com o codigo de src/ml)
FROM base AS notebooks
RUN pip install -r requirements.txt -r requirements-ml.txt -r requirements-notebooks.txt
COPY params params
COPY src src
COPY app_ml app_ml
COPY notebooks notebooks
COPY data/ml data/ml
COPY data/bronze/cnes data/bronze/cnes
RUN useradd --create-home --uid 10001 app && chown -R app:app /app
USER app
EXPOSE 8888
# Uso local: sem token. NAO exponha esta porta na internet (o compose publica so em 127.0.0.1).
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--ServerApp.token=", "--ServerApp.password=", "--notebook-dir=/app/notebooks"]
