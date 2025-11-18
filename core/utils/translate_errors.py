from re import compile
from django.utils.translation import gettext as _ # type: ignore

class ErrorTranslator:
    """
    Clase para traducir errores de validación de DRF al español.
    Proporciona métodos para traducir diferentes tipos de errores comunes.
    """
    
    def __init__(self):
        """
        Inicializa el traductor con un diccionario de traducciones comunes
        y patrones de expresiones regulares para casos específicos.
        """
        self.translations = {
            "This field is required."       : _("Este campo es obligatorio."),
            "Method \"PUT\" not allowed."   : _("El método no es permitido."),
            "Method \"GET\" not allowed."   : _("El método no es permitido."),
            "Method \"POST\" not allowed."  : _("El método no es permitido."),
            "Method \"PATCH\" not allowed." : _("El método no es permitido."),
            "Method \"DELETE\" not allowed.": _("El método no es permitido."),
            "This field is too short."      : _("Este campo es demasiado corto."),
            "This field may not be blank."  : _("Este campo no puede estar vacío."),
            "This value is not a valid integer.": _("Este valor no es un número entero válido."),
            "Ensure this field has at least 1 character."   : _("Este campo debe tener al menos 1 carácter."),
            "Ensure this field has at least 8 characters."  : _("Este campo debe tener al menos 8 carácteres."),
            "Authentication credentials were not provided." : _("No se proporcionaron credenciales de autenticación."),
            "Unable to log in with provided credentials."   : _("No se pudo iniciar sesión con las credenciales proporcionadas."),
            "Given token not valid for any token type"      : _("El token proporcionado no es válido para ningúno de los tipos de token.")
        }
        
        # Compilamos la expresión regular para errores de "no encontrado"
        self.generic_not_found_pattern = compile(r"No (\w+) matches the given query\.")
    
    def process_error_message(self, msg):
        """
        Procesa un solo mensaje de error y lo traduce según reglas predefinidas.
        
        Args:
            msg: El mensaje de error a traducir
            
        Returns:
            El mensaje traducido
        """
        if not isinstance(msg, str):
            return str(msg)
            
        # 1. Traducción directa desde el diccionario
        if msg in self.translations:
            return self.translations[msg]
            
        # 2. Revisión de "Invalid pk"
        if "Invalid pk" in msg:
            id_part = msg.split('"')[1] if '"' in msg else ""
            return _("El objeto con el ID {} no existe.".format(id_part))
            
        # 3. Revisión de errores de unicidad
        if "already exists" in msg.lower():
            return _("Ya existe un registro con este valor.")
            
        # 4. Revisión de error tipo "No X matches..."
        match = self.generic_not_found_pattern.search(msg)
        if match:
            entity = match.group(1)
            return _("No se encontró ningún {} con los datos proporcionados.".format(entity))
            
        # 5. Mensaje no reconocido: mantener original
        return msg
    
    def translate(self, errors):
        """
        Traduce los errores de validación según su tipo (dict, list, str).
        
        Args:
            errors: Errores a traducir (puede ser dict, list o str)
            
        Returns:
            Los errores traducidos en el mismo formato que fueron recibidos
        """
        # Caso: diccionario de errores por campo
        if isinstance(errors, dict):
            formatted_errors = {}
            for key, values in errors.items():
                # Asegurarnos que values sea una lista
                if not isinstance(values, list):
                    formatted_errors[key] = self.process_error_message(values)
                    continue
                    
                # Procesamos solo el primer error por campo
                if values:
                    if isinstance(values[0], dict):
                        formatted_errors[key] = values[0]  # O procesar recursivamente si es necesario
                    else:
                        formatted_errors[key] = self.process_error_message(values[0])
                else:
                    formatted_errors[key] = ""
                    
            return formatted_errors

        # Caso: lista de errores
        elif isinstance(errors, list):
            return [self.process_error_message(error) for error in errors]

        # Caso: string plano de error
        elif isinstance(errors, str):
            return self.process_error_message(errors)

        # Fallback si no es dict, list ni str
        return errors

# 
# translated_errors = error_translator.translate(api_errors)