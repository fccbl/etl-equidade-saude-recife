# EquiDados v2 - imagem do app Streamlit.
#   docker build -t equidados .
#   docker run --rm -p 8501:8501 --env-file producao.env equidados
FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    EQUIDADOS_AMBIENTE=producao \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Nao roda como root
RUN useradd --create-home --uid 10001 app && chown -R app:app /app
USER app

EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request,os;urllib.request.urlopen('http://127.0.0.1:%s/_stcore/health' % os.environ.get('PORT','8501'))"

# PORT e definido por Cloud Run / Render; localmente usa 8501.
CMD ["sh", "-c", "python scripts/gerar_secrets.py; streamlit run streamlit_app.py --server.port=${PORT:-8501} --server.address=0.0.0.0"]
