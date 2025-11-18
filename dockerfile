FROM python:3.13-slim

# Establece directorio de trabajo
WORKDIR /usr/src/app

# Copia primero los archivos necesarios para instalar dependencias
COPY requirements.txt .

# Instala dependencias del sistema y luego las de Python
RUN apt-get update && \
    apt-get install -y gcc default-libmysqlclient-dev pkg-config && \
    pip install --no-cache-dir -r requirements.txt && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Copia el resto del proyecto
COPY . .