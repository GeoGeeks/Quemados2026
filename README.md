# Diciembre en cenizas

Sitio sobre las personas y los animales que lastima la pólvora en Colombia. Un proyecto de Esri Colombia y GeoGeeks.
No es una publicación del Instituto Nacional de Salud (INS).

## Actualización de cifras

`.github/workflows/sitio.yml` consulta el tablero público del INS tres veces al día en diciembre y enero (6:23 p. m., 8:23 p. m. y 7:23 a. m., hora de Colombia; GitHub puede demorarse). También corre con cada cambio en `main` y a mano, en **Actions → Actualizar y publicar → Run workflow**.

Si el INS no responde o algo no suma, el sitio conserva las últimas cifras buenas y la corrida queda en rojo.

Las cifras de animales, las historias y las recomendaciones no se actualizan solas: están en `datos/construir.py`, con su fuente y su fecha.

## Servidor propio

Instalación, tarea programada, vuelta atrás y fallas: [`servidor/LEEME.md`](servidor/LEEME.md).

## Editar

| Qué | Dónde |
|---|---|
| Textos y fuentes | `datos/construir.py` (no los `.html`: se generan) |
| Estilos | `web/sitio.css` |
| Relato del inicio | `web/inicio.js` |
| Mapa, buscador y lista | `web/cifras.js` |

Para verlo en su equipo, con Python 3 y sin instalar nada más:

```
python3 datos/actualizar.py
python3 datos/construir.py
python3 -m http.server 8000 --directory web
```

## Créditos

Personas: [INS](https://portalsivigila.ins.gov.co/Paginas/datos.aspx?cod=357), datos preliminares. Límites: DANE, Marco Geoestadístico Nacional 2021. Mapa: ArcGIS Maps SDK for JavaScript. Letra: Avenir Next, enlazada desde la CDN de Esri (no copiar los archivos al repositorio); de respaldo, Figtree, licencia OFL. Imágenes hechas con inteligencia artificial. Las demás fuentes están en la página «Acerca».
