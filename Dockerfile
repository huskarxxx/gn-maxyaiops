FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py ./
COPY data ./data
COPY assets ./assets
COPY .streamlit ./.streamlit
RUN useradd -m app && mkdir state && chown app state
USER app
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true", "--server.maxUploadSize=5", "--browser.gatherUsageStats=false"]
