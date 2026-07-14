import os                          # Para interactuar con las variables del sistema operativo
import pymysql                     # Conector nativo de Python para bases de datos MySQL (Laragon)
import requests                    # Librería para hacer peticiones HTTP directas (conexión con Groq)
from fastmcp import FastMCP        # Framework oficial para levantar el servidor MCP de forma ágil
from dotenv import load_dotenv     # Para cargar las credenciales secretas desde el archivo .env

# Extraigo y cargo en memoria las variables de entorno desde mi archivo .env
load_dotenv()

# Inicializo mi servidor MCP asignándole un nombre descriptivo para el Inspector
mcp = FastMCP("Servidor Demo")

@mcp.tool
def suma(a: int, b: int) -> int:
    """Desarrollé una operación aritmética básica de adición entre dos operandos enteros."""
    return a + b 

@mcp.tool
def saludar(nombre: str) -> str:
    """Construye una cadena de texto estructurada para retornar un saludo personalizado con el nombre."""
    return f"Hola {nombre}"

@mcp.tool
def crear_archivo(nombre_archivo: str, contenido: str) -> str:
    """Programé el acceso al sistema de archivos local para escribir flujos de texto en formato UTF-8."""
    try:
        # Abro el archivo en modo escritura forzando codificación UTF-8 para evitar errores de caracteres
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(contenido)
        return f"Archivo '{nombre_archivo}' creado correctamente."
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool
def consultar_base_datos(query: str) -> str:  
    """Establece conexión con Laragon y ejecuta consultas SQL crudas mapeando el .env."""
    try:
        # Realizo el enlace con el gestor de MySQL usando las variables asignadas en mi .env
        conn = pymysql.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            autocommit=True  # Con esto me aseguro de que cualquier cambio o inserción se aplique al instante
        )
        cursor = conn.cursor()
        
        # Obtengo el nombre asignado a mi base de datos en el archivo de configuración y lo selecciono
        db_name = os.getenv("DB_NAME")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        cursor.execute(f"USE {db_name}")
        
        # Definí y creé la estructura de la tabla de control escolar con mi firma académica
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alumnos_JCR (
                id_JCR INT AUTO_INCREMENT PRIMARY KEY,
                nombre_JCR VARCHAR(100) NOT NULL,
                carrera_JCR VARCHAR(100) NOT NULL
            )
        """)
        
        # Verifico si la tabla no tiene registros para insertar un alumno de prueba automáticamente
        cursor.execute("SELECT COUNT(*) FROM alumnos_JCR")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO alumnos_JCR (nombre_JCR, carrera_JCR) VALUES ('Jesus Ceron', 'Sistemas Computacionales')")

        # Proceso y ejecuto la consulta SQL enviada por el usuario desde el Inspector
        cursor.execute(query) 
        filas = cursor.fetchall()
        
        # Mapeo los nombres de las columnas para poder organizar los datos de manera limpia
        columnas = [desc[0] for desc in cursor.description]
        cursor.close()
        conn.close()
        
        if not filas:
            return f"Consulta ejecutada en {db_name}, pero no hay registros."
            
        # Asigné un formato estético a la respuesta para presentar los resultados como una tabla estructurada
        resultado = f"Resultados desde MySQL (Laragon):\n" + " | ".join(columnas) + "\n" + "-"*40 + "\n"
        for fila in filas:
            resultado += " | ".join(str(val) for val in fila) + "\n"
        return resultado
        
    except Exception as e:
        return f"Error en la BD de Laragon: {str(e)}"

@mcp.tool
def preguntar_a_ia(prompt: str) -> str:
    """Diseñé el consumo directo del endpoint de GroqCloud mediante HTTP para el procesamiento de lenguaje natural."""
    # Ejecuto una validación estricta para asegurar que mi clave de la API esté configurada
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return "Error: No se encontró la GROQ_API_KEY en tu archivo .env"
        
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    # Agregué cabeceras con la especificación estándar de User-Agent para garantizar estabilidad en la conexión
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    # Implementé una sanitización para evitar fallos si el texto del prompt incluye acentos o caracteres especiales
    prompt_limpio = prompt.encode('utf-8', errors='ignore').decode('utf-8')
    
    # Defino la estructura del payload apuntando al modelo de alto rendimiento seleccionado y limitando la respuesta
    data = {
        "model": "llama-3.3-70b-versatile", 
        "messages": [
            {"role": "system", "content": "Eres un asistente de IA integrado en un servidor MCP."},
            {"role": "user", "content": prompt_limpio}
        ],
        "temperature": 0.6,
        "max_tokens": 300
    }
    
    try:
        # Lanzo la petición HTTP tipo POST definiendo un tiempo máximo de espera de 10 segundos
        response = requests.post(url, headers=headers, json=data, timeout=10)
        
        # En caso de que la respuesta del servidor sea correcta (HTTP 200), extraigo la respuesta de la IA
        if response.status_code == 200:
            respuesta_json = response.json()
            contenido_ia = respuesta_json["choices"][0]["message"]["content"]
            return f"Respuesta:\n{contenido_ia}"
        else:
            return f"Error de la API de Groq (Status {response.status_code}): {response.text}"
            
    except Exception as e:
        # Capturo las excepciones de red (como el Error 10054) para evitar que el servidor MCP colapse
        return f"Error de conexión con Groq: {str(e)}"

if __name__ == "__main__":
    # Arranco la ejecución formal de mi servidor MCP para quedar a la escucha de peticiones del cliente
    mcp.run()