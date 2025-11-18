# Guía para configurar un contenedor MariaDB con Docker

## Crear el contenedor
Para crear un contenedor basado en la imagen oficial de MariaDB y exponer el puerto 3306 en local, ejecuta el siguiente comando:

```bash
docker run -d --name sql -e MYSQL_ROOT_PASSWORD=1234 -p 3306:3306 mariadb
```

## Eliminar y crear la base de datos
Si deseas eliminar la base de datos `prueba_dj` y volver a crearla, usa:

```bash
docker exec -t sql mariadb -u root -p1234 -e "DROP DATABASE IF EXISTS prueba_dj; CREATE DATABASE prueba_dj;"
```

## Instalar dependencias
El siguiente comando crea, activa e instala lo necesario:

```bash
python -m venv venv; venv\Scripts\activate; pip install -r requirements.txt
```

## Actualizar dependencias
El siguiente comando crea, activa y actualiza las dependencias necesarias:

```bash
python -m venv venv; venv\Scripts\activate; pip install pipreqs; pipreqs . --force 
```

## Crear una copia de seguridad de la base de datos
Para generar un respaldo de la base de datos `prueba_dj`, ejecuta:

```bash
docker exec -t sql mariadb-dump -u root -p1234 --skip-comments --skip-dump-date --compact prueba_dj > respaldoPrueba_dj.sql
```
### En caso de error
```bash
sed -i '1d' respaldoPrueba_dj.sql
```

## Restaurar una copia de seguridad
Si necesitas restaurar un respaldo previo de la base de datos, usa:

```bash
docker exec -i sql mariadb -u root -p1234 prueba_dj < respaldoPrueba_dj.sql
```

# 📂 **Estructura del Proyecto**
```
/core
  ├── /api                   # Implementación de la API
  │   ├── model_req_api.py   # Contiene la clase base que maneja las consultas
  ├── /migrations            # Migraciones de base de datos
  ├── models.py              # Modelos de base de datos
  ├── serializers.py         # Serializadores específicos para la API
  ├── urls.py                # Rutas de la aplicación
  ├── views.py               # Vistas de la API

/dja
  ├── urls.py                # Rutas globales del proyecto
```

## Eliminar del stach
Si necesitas excluir un archivo para que no cargue a git, usa:

```bash
git rm --cached archivo
```