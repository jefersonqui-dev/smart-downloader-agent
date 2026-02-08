# 🤖 Smart Media Ingestion Agent

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Status](https://img.shields.io/badge/status-active-success)](https://github.com/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

## 🚀 Visión del Proyecto: Plataforma de Ingesta Automatizada

Este repositorio aloja el **Core Agent**, un motor de extracción y curaduría de medios diseñado como el módulo fundacional para una plataforma escalable de gestión de contenidos basada en IA.

A diferencia de los "downloaders" tradicionales, este sistema implementa una **arquitectura híbrida** que combina automatización de navegadores (RPA) con extracción nativa de flujos de datos, sentando las bases para futuros agentes autónomos capaces de aprender preferencias de usuario y gestionar bibliotecas multimedia masivas en la nube.

### 🌟 Potencial de Escalabilidad (Roadmap)
Este agente es el primer paso hacia una arquitectura de microservicios:
1.  **Fase Actual:** Agente local de extracción y filtrado inteligente.
2.  **Fase 2 (Cloud):** Despliegue en contenedores (Docker) con gestión de sesiones persistentes en la nube.
3.  **Fase 3 (AI Integration):** Los metadatos recolectados alimentarán un modelo de ML para recomendación predictiva y clasificación automática de géneros musicales, superando los algoritmos estándar de las plataformas de streaming.

---

## ✨ Características Técnicas

*   **Autenticación Persistente Robusta:** Utiliza `Playwright` con contextos de navegador persistentes para manejar sesiones seguras (Google/YouTube Auth) sin ser detectado como bot.
*   **Filtrado Heurístico Inteligente:** Algoritmo propio (`es_musica_filtro`) que analiza metadatos, duración y semántica del título para distinguir "Música real" de "Videoclips con intro", "Podcasts" o "Gameplays".
*   **Pipeline de Audio de Alta Fidelidad:** Integración con `FFmpeg` para post-procesamiento de audio a 192kbps MP3 con inyección de metadatos.
*   **Gestión de Estado:** Sistema de historial local (`historial_descargas.txt`) para evitar duplicidad y optimizar el ancho de banda en ejecuciones recurrentes.
*   **Resiliencia:** Manejo avanzado de excepciones y reconexión automática en caso de fallos de red.

---

## 🛠️ Requisitos del Sistema

Para ejecutar este agente en cualquier entorno (Local o Servidor):

1.  **Python 3.10** o superior.
2.  **FFmpeg:** Motor de procesamiento de audio (Debe estar instalado y accesible en el PATH del sistema).
    *   *Windows:* `winget install ffmpeg` o descargar manual.
    *   *Linux:* `sudo apt install ffmpeg`
    *   *Mac:* `brew install ffmpeg`

---

## 📦 Instalación y Despliegue Rápido

Hemos automatizado el proceso de despliegue para entornos Windows.

### Opción A: Instalación Automática (Recomendada)
1. Descarga el repositorio.
2. Haz doble clic en el archivo `install_and_run.bat`.
   * Este script creará el entorno virtual, instalará las dependencias y lanzará el agente.

### Opción B: Instalación Manual (Desarrolladores)

```bash
# 1. Clonar repositorio
git clone <url-repo>
cd agenteDescargas

# 2. Crear entorno virtual
python -m venv venv

# 3. Activar entorno
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Instalar binarios de navegador
playwright install chromium
```

---

## 🎮 Guía de Uso

1.  **Ejecutar el Agente:**
    ```bash
    python agente_descargas.py
    ```
2.  **Primera Ejecución (Login):**
    *   El agente abrirá una ventana de navegador controlada (Chromium).
    *   **Acción Manual:** Inicia sesión en tu cuenta de YouTube/Google en esa ventana.
    *   Navega a tu lista de "Me gusta" (Liked Videos).
    *   Vuelve a la terminal y presiona `ENTER` cuando estés listo.
3.  **Funcionamiento Autónomo:**
    *   El agente escaneará tu lista, filtrará el contenido y descargará la música en la carpeta `./musica_descargada`.
    *   Las siguientes ejecuciones recordarán tu sesión y solo descargarán el contenido nuevo.

---

## 📂 Estructura del Proyecto

```plaintext
agenteDescargas/
├── chrome-profile/       # Persistencia de sesión (Cookies/Auth) - NO SUBIR A GIT
├── musica_descargada/    # Output de archivos MP3
│   └── historial_descargas.txt # Base de datos local de items procesados
├── agente_descargas.py   # Core Logic (Crawler + Downloader + Filter)
├── agente.ipynb          # Notebook para experimentación y análisis de datos
├── install_and_run.bat   # Script de despliegue automático
├── requirements.txt      # Dependencias del proyecto
└── README.md             # Documentación
```

---

## 🤝 Contribución y Automatización IA

Este proyecto está diseñado para ser extendido mediante agentes de IA. Las áreas de mejora inmediata incluyen:
- [ ] Implementación de **Whisper (OpenAI)** para transcripción automática de letras.
- [ ] Análisis de sentimiento de las letras descargadas.
- [ ] API REST con **FastAPI** para controlar el agente remotamente desde una interfaz web.

---
*Developed with ❤️ by [Jeferson Quiguantar]*
