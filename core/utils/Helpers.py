# region importando librerias necesarias
from os import getcwd
from shutil import move
from pathlib import Path
from zipfile import ZipFile
from base64 import b64encode
from cryptography.fernet import Fernet
from requests import request, exceptions
from json import load, dump, JSONDecodeError
# endregion importando librerias necesarias

relativePath = getcwd()
KEYENCRYPT = "ecTNu1JkrN8WOEZQ667dOGOqBcS9Peh0RShN83l1WK0="
f = Fernet(KEYENCRYPT)
# endregion importando librerias necesarias

# region Creando una clase
class Helpers:
    # Contructores e inicializadores
    def __init__(self):
        self.__routeConfig = relativePath + "/config.json"
        self.str_xml = self.get_routes("Folder_xml", "Value")
        self.str_pdf = self.get_routes("Folder_pdf", "Value")
        self.str_zip = self.get_routes("Folder_zip", "Value")

    # region Metodos
    # Nos ayuda para traer las rutas completas del config
    def get_routes(self, key, value):
        data = self.get_value(key, value)        
        fullpath = relativePath + data
        return fullpath
    
    def encriptar_data(self, valor: str):
        """
            Se encrypta un dato dado, en tipo str para
            hacer su encryptación a través de la llave
            recibida en el llamado del metodo
        - `Args:`
            - valor (str): Valor del metodo a encryptar
        - `Returns:`
            - str: Valor encryptado
        """
        token = f.encrypt(str.encode(valor)).decode("utf-8")
        return token
        
    def desencriptar_data(self, valor: str):
        """
            Toma la llave de encriptación, y el
            valor a desencriptar, y retorna el valor
            en formato str.
            - `Args:`
                - valor (str): Valor a desencriptar
            - `Returns:`
                - texto (str): Valor desencriptado en UTF8
        """
        texto = f.decrypt(valor)
        return texto.decode("utf-8")

    # Nos ayuda a extraer un valor del config
    def get_value(self, key, value = None):
        with open(self.__routeConfig, "r", encoding="utf-8") as file:
            config = load(file)

        return str(config.get(key, {}).get(value, "")) if value is not None else config.get(key, {})
        
    def get_json(self, ruta_archivo):
        """Carga un archivo JSON local y lo devuelve como un diccionario."""
        try:
            with open(ruta_archivo, "r", encoding="utf-8") as archivo:
                return load(archivo)  # Convierte el JSON en un diccionario de Python
        except FileNotFoundError:
            print(f"❌ Error: El archivo '{ruta_archivo}' no existe.")
        except JSONDecodeError:
            print(f"❌ Error: El archivo '{ruta_archivo}' no tiene un formato JSON válido.")
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
        
        return None  # Retorna None si hay un error
    
    def save_json(self, ruta_archivo, datos):
        """Guarda un diccionario en un archivo JSON."""
        try:
            with open(ruta_archivo, "w", encoding="utf-8") as archivo:
                dump(datos, archivo, ensure_ascii=False, indent=4)
            print(f"✅ Archivo guardado correctamente en '{ruta_archivo}'")
        except Exception as e:
            print(f"❌ Error al guardar el archivo '{ruta_archivo}': {e}")

    # Nos permite realizar el conteo de las carpetas
    def count_utils(self, ruta, tipo = "is_file"):
        """
        Cuenta archivos o carpetas según el tipo especificado.
        tipo: 'is_file' para contar archivos, 'is_dir' para contar carpetas.
        """
        count = 0
        for path in Path(ruta).iterdir():
            if getattr(path, tipo)():
                count += 1
        return count
        
    def descomprimir_zip(self, zip_file_path):
        """
        Descomprime completamente un archivo ZIP específico.
        zip_file_path (str o Path): Ruta al archivo ZIP a descomprimir.
        """
        zip_path = Path(zip_file_path)

        if not zip_path.exists() or zip_path.suffix.lower() != ".zip":
            print(f"No se encontró el archivo ZIP: {zip_path}")
            return

        try:
            with ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.str_zip)
            zip_path.unlink()  # Elimina el archivo ZIP después de descomprimirlo
        except Exception as e:
            print(f"Error descomprimiendo {zip_path.name}: {e}")

    def move_file(self, destination_path, extension):
        """
        Mueve archivos con la extensión dada desde self.str_zip hacia destination_path.

        Parámetros:
            destination_path (str o Path): Ruta donde se moverán los archivos.
            extension (str): Extensión de los archivos a mover (sin el punto).
        """
        try:
            origen  = Path(self.str_zip)
            destino = Path(destination_path)

            # Crear la carpeta de destino si no existe
            destino.mkdir(parents=True, exist_ok=True)

            for file in origen.glob(f"*.{extension}"):
                destino_final = destino / file.name
                move(str(file), str(destino_final))

        except Exception as e:
            print(f"Error al mover el archivo: {e}")

    def delete_files(self, destination_path, extension):
        """
        Elimina archivos con la extensión dada.

        Parámetros:
            extension (str): Extensión de los archivos a eliminar (sin el punto).
        """
        try:
            carpeta = Path(destination_path)

            for file in carpeta.glob(f"*.{extension}"):
                file.unlink()

        except Exception as e:
            print(f"Error al eliminar archivos: {e}")
    
    def to_base64(self, extension = "pdf"):
        """
        Abre un PDF desde la ruta dada y retorna su contenido en base64.
        Si no es válido o ocurre un error, retorna False.
        """
        try:
            path_generic = getattr(self, f"str_{extension}")
            folder_pdf = Path(path_generic)
            for file in folder_pdf.glob(f"*.{extension}"):
                if file.exists() and file.suffix.lower() == f".{extension}":
                    with open(file, "rb") as f:
                        contenido = f.read()
                        contenido_base64 = b64encode(contenido).decode("utf-8")
                        return contenido_base64
            print("No se encontró ningún archivo válido.")
            return False

        except Exception as e:
            print(f"Error al leer o codificar el archivo: {e}")
            return False
    
    def xml_str(self):
        """
        Lee el archivo XML desde la ruta dada y lo retorna en formato bytes.
        Ideal para guardar en campos BinaryField o longblob.
        """
        try:
            folder_pdf = Path(self.str_xml)
            for file in folder_pdf.glob("*.xml"):
                if file.exists() and file.suffix.lower() == ".xml":                    
                    with open(file, "r", encoding = "utf-8") as file:
                        xml_content = file.read()
                        return xml_content.lstrip()
            print("No se encontró ningún archivo PDF válido.")
            return False

        except Exception as e:
            print(f"Error al leer o codificar el PDF: {e}")
            return False
    
    def request_api(self, method, endpoint, data=None, token=None):
        headers = {
            'Host': 'localhost'  
        }

        if token:
            headers['Authorization'] = f'Bearer {token}'

        try:
            # Se usa 'requests.request' para realizar la solicitud genérica
            response = request(
                method=method,
                url=endpoint,
                headers=headers,
                json=data if method in ['POST', 'PUT', 'PATCH'] else None,
                params=data if method == 'GET' else None,
                timeout=5
            )
            
            # Retorna el JSON solo si el status es 200 o 201
            #print(response.json() if response.status_code in (200, 201) else response.text)
            return response.json() if response.status_code in (200, 201) else None

        except exceptions.RequestException as e:
            print(f"Error en la solicitud {method}: {e}")
            return None
    
    # metodo para validar la respuesta del api
    def check_response(self, response) -> bool:
        if response and (response.get("status_code") == 200 or response.get("status_code") == 201):
            return True
        return False

    # endregion Metodos
# endregion