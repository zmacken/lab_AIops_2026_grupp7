FROM python:3.11-slim
WORKDIR /app/
COPY frontend frontend
RUN pip install --no-cache-dir uv
WORKDIR /app/frontend
RUN uv sync --no-dev
EXPOSE 8501
CMD ["uv","run","streamlit","run","src/frontend/app.py","--server.port","8501","--server.address","0.0.0.0"]