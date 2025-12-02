# 🎬 AI YouTube Shorts Generator - Guía de Uso

## ¿Qué hace este programa?

Este programa **descarga automáticamente los últimos videos de un canal de YouTube**, analiza los momentos más impactantes basándose en el audio, y **crea un compilation short vertical de ~60 segundos** listo para subir a YouTube Shorts.

## 🚀 Cómo usar

### Comando básico

```bash
cd c:\Users\danie\Desktop\ia
python main.py "https://www.youtube.com/@elrubiusOMG"
```

Este comando:
- Descarga los últimos 5 videos de ElRubius
- Analiza cada video para encontrar los momentos más emocionantes
- Selecciona los mejores momentos
- Crea un short de ~60 segundos en formato vertical (9:16)
- Aplica crop inteligente centrado en las caras
- Añade subtítulos automáticos

### Opciones avanzadas

```bash
# Analizar solo 3 videos y crear un short de 45 segundos
python main.py "https://www.youtube.com/@elrubiusOMG" --num-videos 3 --duration 45

# Usar un nombre personalizado para el archivo de salida
python main.py "https://www.youtube.com/@elrubiusOMG" --output "mi_short.mp4"

# Permitir máximo 3 clips del mismo video
python main.py "https://www.youtube.com/@elrubiusOMG" --max-per-video 3
```

### Parámetros disponibles

| Parámetro | Descripción | Por defecto |
|-----------|-------------|-------------|
| `channel_url` | URL del canal de YouTube (requerido) | - |
| `--num-videos` | Número de videos recientes a analizar | 5 |
| `--duration` | Duración objetivo del short (segundos) | 60 |
| `--output` | Nombre del archivo de salida | compilation_short.mp4 |
| `--max-per-video` | Máximo de clips por video | 2 |

## 📋 Requisitos

Asegúrate de tener instaladas las dependencias:

```bash
pip install yt-dlp moviepy openai-whisper mediapipe numpy torch opencv-python
```

O usando el archivo requirements.txt:

```bash
pip install -r requirements.txt
```

## 🎯 Ejemplo completo

```bash
# Ir al directorio del proyecto
cd c:\Users\danie\Desktop\ia

# Ejecutar el generador
python main.py "https://www.youtube.com/@elrubiusOMG" --num-videos 3 --duration 60

# El programa mostrará el progreso:
# 1. Fetching videos...
# 2. Downloading videos...
# 3. Analyzing for highlights...
# 4. Selecting best moments...
# 5. Creating compilation...

# Al terminar, tendrás: compilation_short.mp4
```

## 📁 Estructura del proyecto

```
ia/
├── main.py              # Script principal (ejecútalo aquí)
├── downloader.py        # Descarga videos del canal
├── analyzer.py          # Detecta y rankea highlights
├── editor.py            # Crea el compilation short
├── cropper.py           # Crop inteligente con detección de caras
├── subtitler.py         # Genera subtítulos con Whisper
├── requirements.txt     # Dependencias
└── downloads/           # Videos descargados (se crea automáticamente)
```

## ⚡ Proceso automático

El sistema hace todo esto automáticamente:

1. **Fetch** → Obtiene URLs de los últimos N videos del canal
2. **Download** → Descarga los videos en calidad óptima
3. **Analyze** → Analiza el audio de cada video para encontrar picos de emoción
4. **Rank** → Puntúa cada momento basándose en:
   - Intensidad del audio (volumen)
   - Duración ideal (prefiere clips de 3-8 segundos)
   - Varianza del audio (cambios súbitos = más emocionante)
5. **Select** → Selecciona los mejores momentos manteniendo diversidad
6. **Compile** → Crea un video vertical combinando los clips
7. **Crop** → Aplica crop inteligente detectando caras en cada clip
8. **Subtitle** → Genera y añade subtítulos automáticos

## 💡 Consejos

- **Primera ejecución**: Puede tardar más porque descarga el modelo Whisper
- **Tiempo estimado**: 15-30 minutos para 5 videos (depende de su duración)
- **Formato de salida**: MP4 vertical 1080x1920 (optimizado para Shorts)
- **Almacenamiento**: Los videos se guardan en `downloads/` por si quieres reutilizarlos

## 🎨 Personalización

Si quieres ajustar cómo se detectan los highlights, edita `analyzer.py`:
- `threshold_factor`: Mayor = solo los momentos MÁS intensos (default: 1.5)
- `min_duration`: Duración mínima de un highlight en segundos (default: 3)

## ❓ Solución de problemas

**"No videos found"**: Verifica que la URL del canal sea correcta
**Error de ffmpeg**: Asegúrate de tener ffmpeg instalado en el sistema
**Error de ImageMagick**: Los subtítulos requieren ImageMagick instalado

## 🏁 ¡Listo!

Ahora puedes generar shorts automáticamente de cualquier canal de YouTube. El video resultante estará listo para subir directamente a YouTube Shorts.
