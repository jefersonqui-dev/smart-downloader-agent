import asyncio
import logging
import sys
import os
import nest_asyncio
from pathlib import Path
from playwright.async_api import async_playwright
import yt_dlp
from tqdm import tqdm

# --- CONFIGURACIÓN DE ENTORNO ---
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

nest_asyncio.apply()

# --- CONFIGURACIÓN DEL AGENTE ---
LIKES_URL = "https://www.youtube.com/playlist?list=LL"
USER_DATA_DIR = os.path.abspath("chrome-profile")
DOWNLOAD_DIR = Path("./musica_descargada")
HISTORY_FILE = DOWNLOAD_DIR / "historial_descargas.txt" # Archivo para rastrear descargas

# Configuración de Logs profesional
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] 🤖 %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("AgenteMusica")

# --- LÓGICA DE NEGOCIO ---

def es_musica_filtro(info):
    """Filtra videos para asegurar que sean canciones y no podcasts/vlogs/gameplays."""
    titulo = info.get('title', '').lower()
    duracion = info.get('duration', 0)
    categories = info.get('categories', [])
    channel = info.get('uploader', '').lower()
    
    # 1. Filtro de Bloqueo Inmediato (Negativo)
    # Si tiene estas palabras, 99% seguro que NO es una canción deseada
    negative_keywords = [
        'gameplay', 'tutorial', 'review', 'vlog', 'reacción', 'reaction', 
        'resumen', 'noticia', 'podcast', 'full album', 'completo', 
        'unboxing', 'trailer', 'guía', 'guide', 'curso'
    ]
    if any(nk in titulo for nk in negative_keywords):
        return False, "Detectado contenido no musical (Tutorial/Gameplay/Vlog)"

    # 2. Regla de Duración (entre 30s y 15 min)
    # Se amplió un poco para permitir canciones punk cortas o progresivas largas
    if not (30 < duracion < 900):
        return False, f"Duración atípica ({int(duracion/60)}m {duracion%60}s)"
        
    # 3. Indicadores Fuertes de Música (Positivo)
    positive_keywords = [
        'video oficial', 'official video', 'audio', 'lyrics', 'letra', 
        'feat', 'ft.', 'remix', 'topic', 'tema', 'prod.', 'session', 
        'cover', 'karaoke', 'banda', 'orquesta', 'symphony', 'op.', 
        'soundtrack', 'ost', 'canción', 'music'
    ]
    
    # Si YouTube lo categorizó explícitamente como Música
    if 'Music' in categories or 'Music' in info.get('tags', []):
        return True, "Categoría: Música (YouTube Metadata)"
        
    # Si es un canal de "Topic" (Canales generados por YouTube Music)
    if 'topic' in channel:
        return True, "Canal de Artista (Topic)"

    # Buscamos palabras clave en el título
    if any(pk in titulo for pk in positive_keywords):
        return True, "Palabra clave musical detectada en título"
        
    return False, "No se identificó como música con certeza"

async def descargar_audio_nativo(url):
    """Descarga audio usando yt-dlp con barra de progreso y control de duplicados."""
    logger.info(f"⬇️ Iniciando descarga: {url}")
    
    # Hook para la barra de progreso
    pbar = None
    
    def progress_hook(d):
        nonlocal pbar
        if d['status'] == 'downloading':
            if pbar is None:
                # Inicializar barra
                total = d.get('total_bytes') or d.get('total_bytes_estimate')
                pbar = tqdm(total=total, unit='B', unit_scale=True, desc="Descargando")
            
            downloaded = d.get('downloaded_bytes', 0)
            pbar.update(downloaded - pbar.n)
            
        elif d['status'] == 'finished':
            if pbar:
                pbar.close()
            logger.info("✅ Conversión a MP3 en proceso...")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': str(DOWNLOAD_DIR / '%(title)s.%(ext)s'),
        'download_archive': str(HISTORY_FILE), # ESTO EVITA RE-DESCARGAS
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True,
        'no_warnings': True,
        'progress_hooks': [progress_hook],
    }

    def run_download():
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Primero extraemos info para verificar si ya está en el archivo sin descargar
            # (Aunque download_archive lo hace, esto nos permite loguearlo bonito)
            try:
                info = ydl.extract_info(url, download=True) # download=True activará el check de archivo
                return info.get('title')
            except Exception as e:
                # Si yt-dlp lanza error, lo atrapamos
                return None

    try:
        titulo = await asyncio.to_thread(run_download)
        if titulo:
            logger.info(f"✨ Procesado: {titulo}")
        return True
    except Exception as e:
        logger.error(f"❌ Error en descarga: {e}")
        return False

# --- AUTOMATIZACIÓN DE NAVEGADOR (Solo para obtener Links) ---

async def escanear_playlist(page, max_videos=2000):
    logger.info("🕵️ Escaneando lista de reproducción... (Esto puede tardar unos minutos)")
    
    SELECTOR_VIDEO_PLAYLIST = "ytd-playlist-video-renderer a#video-title"
    await page.wait_for_selector(SELECTOR_VIDEO_PLAYLIST, timeout=15000)
    
    extracted_urls = set() # Usamos set para evitar duplicados al instante
    last_count = 0
    stagnant_cycles = 0
    
    # Barra de progreso para el escaneo
    pbar = tqdm(total=max_videos, desc="Escaneando URLs", unit="vid")
    
    while len(extracted_urls) < max_videos:
        # Scroll dinámico: a veces rápido, a veces lento para simular humano y dar tiempo de carga
        await page.evaluate("window.scrollBy(0, 5000)")
        await asyncio.sleep(0.5)
        
        # Recuperamos elementos
        elements = await page.query_selector_all(SELECTOR_VIDEO_PLAYLIST)
        
        current_batch_urls = []
        for el in elements:
            href = await el.get_attribute("href")
            if href:
                clean_url = "https://www.youtube.com" + href.split("&")[0]
                current_batch_urls.append(clean_url)
        
        # Actualizamos el set
        initial_len = len(extracted_urls)
        extracted_urls.update(current_batch_urls)
        new_items = len(extracted_urls) - initial_len
        
        # Actualizamos barra
        pbar.update(new_items)
        
        # Detectamos si hemos llegado al final (no aparecen nuevos videos tras varios intentos)
        if len(extracted_urls) == last_count:
            stagnant_cycles += 1
            if stagnant_cycles > 10: # Si tras 10 scrolls no hay nada nuevo, asumimos fin
                break
        else:
            stagnant_cycles = 0
            
        last_count = len(extracted_urls)
        
    pbar.close()
    return list(extracted_urls)[:max_videos]

# --- ORQUESTADOR PRINCIPAL ---

async def ejecutar_agente(limite=2000):
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    
    logger.info("🚀 Iniciando Agente de Descargas...")
    
    async with async_playwright() as p:
        # Lanzamos navegador con perfil persistente (guarda tu login)
        context = await p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            channel="chrome", # Intenta usar tu Chrome instalado
            headless=False,   # Ver el navegador
            args=["--start-maximized", "--disable-blink-features=AutomationControlled"]
        )
        
        page = await context.new_page()
        
        try:
            logger.info("Navegando a YouTube...")
            try:
                # Navegamos inicialmente
                await page.goto(LIKES_URL, timeout=60000)
            except Exception:
                pass # Ignoramos errores de carga inicial, el usuario controlará
            
            # --- PAUSA MANUAL ROBUSTA ---
            print("\n" + "█"*60)
            print("🔐 ACCIÓN REQUERIDA: INICIO DE SESIÓN")
            print("1. En la ventana de Chrome que se abrió, INICIA SESIÓN en Google/YouTube.")
            print("2. Navega hasta ver tu lista de 'Me gusta'.")
            print("   (La URL debe contener 'list=LL' o mostrar tus videos)")
            print("3. Tómate tu tiempo. No hay límite de tiempo.")
            print("👉 Cuando estés listo y viendo la lista, PRESIONA [ENTER] AQUÍ para continuar.")
            print("█"*60 + "\n")
            
            # Bloqueo hasta que el usuario confirme explícitamente en la consola
            await asyncio.to_thread(input)
            
            logger.info("✅ Confirmación recibida. Analizando la página actual...")
            urls = await escanear_playlist(page, max_videos=limite)
            logger.info(f"🔗 Se encontraron {len(urls)} candidatos.")
            
            # Cerramos navegador, ya no lo necesitamos para descargar
            await context.close()
            
            # Fase de Procesamiento (Sin navegador)
            logger.info("⚙️ Iniciando procesamiento de descargas...")
            
            for i, url in enumerate(urls, 1):
                logger.info(f"[{i}/{len(urls)}] Analizando: {url}")
                
                # Pre-chequeo ligero
                with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                    try:
                        info = ydl.extract_info(url, download=False)
                        es_valido, razon = es_musica_filtro(info)
                        
                        if es_valido:
                            await descargar_audio_nativo(url)
                        else:
                            logger.warning(f"⏩ Saltado ({razon}): {info.get('title')}")
                            
                    except Exception as e:
                        logger.error(f"Error analizando video: {e}")

        except Exception as e:
            logger.error(f"Fallo crítico en el agente: {e}")
        finally:
            logger.info("🏁 Proceso finalizado.")

# Ejecutar script directamente
if __name__ == "__main__":
    try:
        # Intentamos usar el loop existente (si estamos en Jupyter/IPython)
        loop = asyncio.get_running_loop()
        loop.create_task(ejecutar_agente(limite=2000))
    except RuntimeError:
        # Si no hay loop (script normal), creamos uno
        asyncio.run(ejecutar_agente(limite=2000))
