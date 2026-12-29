# Diciembre en cenizas

Sitio web sobre las personas y los animales que lastima la pólvora en Colombia. Muestra los casos por municipio en un mapa, con las cifras del Instituto Nacional de Salud (INS), y las compara con la temporada anterior.

Un proyecto de Esri Colombia y GeoGeeks. No es una publicación del INS.

**Ver el sitio:** https://geogeeks.github.io/Quemados2026/

## Las páginas

| Página | Qué muestra |
|---|---|
| Inicio (`index.html`) | Un relato que avanza al bajar: cada brasa es un caso |
| Cifras (`cifras.html`) | Mapa, buscador de municipios, comparación con la temporada pasada, casos por día y perfil de las personas |
| Historias (`historias.html`) | Casos contados por la prensa y las alcaldías, de personas y de animales |
| Impacto (`impacto.html`) | Lo que deja la pólvora en las personas y en los animales |
| Qué hacer (`prevencion.html`) | Qué hacer ante una quemadura y cómo prevenir |
| Acerca (`acerca.html`) | Fuentes, cálculos propios, lo que no se muestra y créditos |

## Cómo funciona

```
Tablero público del INS  →  datos/actualizar.py  →  web/comun/datos.json  →  el sitio
Textos y fuentes         →  datos/construir.py   →  web/*.html            →  el sitio
```

El sitio son archivos estáticos: no hay base de datos, claves ni paquetes que instalar. El navegador lee las cifras de `datos.json`; no consulta al INS. Antes de escribir ese archivo, `actualizar.py` comprueba que los totales sumen. Si algo no cuadra, se detiene y quedan las cifras anteriores.

## Qué hay en el repositorio

| Carpeta | Contenido |
|---|---|
| `web/` | **El sitio**, lo único que se publica |
| `datos/` | Programas en Python que traen las cifras y arman las páginas |
| `servidor/` | Lo necesario para desplegarlo en un servidor propio |
| `.github/workflows/` | La tarea que actualiza las cifras y publica en GitHub Pages |

**En `web/`**

| Archivo | Para qué sirve |
|---|---|
| `cifras.js` | Mapa, buscador, lista y gráfico por día |
| `inicio.js` | Animación y relato de la portada |
| `paginas.js` | Gráficos de las demás páginas |
| `base.js`, `comun/comun.js` | Lo compartido: menú, botón de compartir, lectura de cifras y formatos |
| `comun/datos.json` | Las cifras. Se genera: no se edita a mano |
| `comun/pais.json` | Siluetas de los departamentos |
| `sitio.css`, `fuentes/`, `img/` | Estilos, letra e imágenes |

**En `datos/`**

| Archivo | Para qué sirve |
|---|---|
| `actualizar.py` | Consulta al INS, comprueba y escribe `datos.json` |
| `ins_fuente.py` | Cómo se lee el tablero del INS |
| `geometria.py`, `puntos.json` | Ubicación de cada municipio en el mapa |
| `construir.py` | Textos, fuentes y armado de las seis páginas |
| `cambio.py` | Detecta si las cifras cambiaron frente al último commit |

## El mapa

Usa [ArcGIS Maps SDK for JavaScript](https://developers.arcgis.com/javascript/latest/) 5.2, cargado desde la CDN de Esri. Está al final de `web/cifras.js`:

- `Map` y `MapView` crean el mapa, sobre un mapa base oscuro de Esri.
- Dos `GraphicsLayer` dibujan los departamentos, con color según los casos, y los municipios, con círculos según los casos.
- `hitTest` detecta el lugar que se toca y `goTo` acerca el mapa hasta él.

## Cómo leer las cifras

- Son **preliminares**: el INS puede corregirlas.
- Los días corresponden al **inicio de síntomas**, no a la fecha del reporte; los más recientes suelen estar incompletos.
- La comparación con la temporada pasada se hace **a la misma fecha**.
- Con menos de 10 casos en un municipio no se muestran las fechas, para no señalar a nadie.

## Actualización de cifras

`.github/workflows/sitio.yml` consulta el tablero público del INS tres veces al día en diciembre y enero (6:23 p. m., 8:23 p. m. y 7:23 a. m., hora de Colombia; GitHub puede demorarse). También corre con cada cambio en `main` y a mano, en **Actions → Actualizar y publicar → Run workflow**.

Si el INS no responde o algo no suma, el sitio conserva las últimas cifras buenas y la corrida queda en rojo.

Las cifras de animales, las historias y las recomendaciones no se actualizan solas: están en `datos/construir.py`, con su fuente y su fecha.

## Servidor propio

En Windows se corre un solo script, `servidor/desplegar.cmd`, y se programa `servidor/actualizar-cifras.cmd`. También hay instrucciones para Linux. La instalación completa, la vuelta atrás y las fallas están en [`servidor/LEEME.md`](servidor/LEEME.md).

## Editar

| Qué | Dónde |
|---|---|
| Textos y fuentes | `datos/construir.py` (no los `.html`: se generan) |
| Estilos | `web/sitio.css` |
| Relato del inicio | `web/inicio.js` |
| Mapa, buscador, lista y gráfico | `web/cifras.js` |

Para verlo en su equipo, con Python 3 y sin instalar nada más:

```
python3 datos/actualizar.py
python3 datos/construir.py
python3 -m http.server 8000 --directory web
```

## Créditos

Personas: [INS](https://portalsivigila.ins.gov.co/Paginas/datos.aspx?cod=357), datos preliminares. Límites: DANE, Marco Geoestadístico Nacional 2021. Mapa: ArcGIS Maps SDK for JavaScript. Letra: Avenir Next, enlazada desde la CDN de Esri (no copiar los archivos al repositorio); de respaldo, Figtree, licencia OFL. Imágenes hechas con inteligencia artificial. Las demás fuentes están en la página «Acerca».
