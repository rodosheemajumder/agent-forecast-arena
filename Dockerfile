FROM node:22-slim AS web
WORKDIR /web
COPY frontend/ .
RUN npm ci && npm run build

FROM python:3.12-slim
RUN apt-get update && apt-get install -y g++
WORKDIR /app
COPY backend backend
COPY db db
COPY engine engine
RUN pip install --no-cache-dir -r backend/requirements-web.txt pybind11
RUN g++ -O3 -std=c++17 -shared -fPIC -pthread $(python -m pybind11 --includes) engine/boot.cpp -o backend/fastboot$(python -c "import sysconfig;print(sysconfig.get_config_var('EXT_SUFFIX'))")
COPY --from=web /web/dist frontend/dist
WORKDIR /app/backend
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}