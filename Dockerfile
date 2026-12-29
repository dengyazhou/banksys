ARG BASE_IMAGE=python:3.11-slim
FROM ${BASE_IMAGE}

ARG PIP_INDEX_URL=https://pypi.org/simple
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --timeout 120 -i "${PIP_INDEX_URL}" -r requirements.txt

COPY data/ ./data/
COPY src/ ./src/
COPY app/ ./app/

# 离线训练并固化模型产物,镜像自带推理所需全部文件
RUN python -m src.train

EXPOSE 8004

CMD ["streamlit", "run", "app/main.py", \
     "--server.address=0.0.0.0", \
     "--server.port=8004", \
     "--server.headless=true", \
     "--browser.gatherUsageStats=false"]
