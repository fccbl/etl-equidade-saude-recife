"""Carrega o .env da v2 antes dos testes, para que os testes de banco nao sejam pulados por engano."""
from dotenv import load_dotenv

load_dotenv()
