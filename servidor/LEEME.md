# Poner el sitio en un servidor propio

El sitio son archivos estáticos. El servidor hace dos cosas: publica una carpeta y corre una tarea que trae las cifras del INS. No hay base de datos ni claves.

## Qué necesita

| Qué | Detalle |
|---|---|
| Servidor web | IIS, nginx o Apache, con **HTTPS** (sin él no funciona «Compartir») |
| Python | 3.9 o posterior, sin paquetes adicionales. Trae las cifras y publica |
| Salida a internet del servidor | `wabi-south-central-us-api.analysis.windows.net` (INS), puerto 443. Si aparece un municipio nuevo, también `gis.audubon.org`; sin él, el punto queda en el centro de su departamento |
| Salida de quien visita | `js.arcgis.com`, `static.arcgis.com`, `services.arcgisonline.com` |
| Proxy | Si la red lo exige, defina `HTTPS_PROXY` para la cuenta que corre la tarea |

Use dos carpetas separadas: el **repositorio** (no se publica) y el **sitio** (la única que ve el servidor web).

## Windows con IIS

Hay dos formas. Sirven el mismo sitio; la A es la más simple.

| Forma | Cuándo | Qué necesita además |
|---|---|---|
| **A. Carpeta en IIS** | Por defecto | Nada: IIS entrega los archivos |
| **B. Servicio en un puerto** | Si prefieren un servicio detrás de IIS, como las aplicaciones Node | Node 18 o posterior, NSSM, URL Rewrite y ARR con el proxy habilitado |

### 1. Traer el código

```
mkdir C:\inetpub\quemados
cd /d C:\inetpub\quemados
git clone https://github.com/GeoGeeks/Quemados2026.git repo
```

### 2. Ajustar los valores, si hace falta

Los valores por defecto están en `servidor\variables.cmd`: sitio en `C:\inetpub\quemados\sitio`, puerto 3050 y NSSM en `C:\nssm\nssm.exe`. Para cambiarlos, cree `servidor\local.cmd`, que git ignora:

```
set "SITIO=D:\sitios\quemados"
set "PYTHON=C:\Python312\python.exe"
set "DIRECCION=https://servidor.ejemplo.co/quemados/"
```

`DIRECCION` es la dirección pública. Solo la usa la imagen que sale al compartir el enlace.

### 3. Publicar y traer las cifras

En una consola como administrador:

```
repo\servidor\publicar.cmd
repo\servidor\actualizar-cifras.cmd --siempre
```

### 4A. Carpeta en IIS

En el Administrador de IIS, agregue una aplicación (por ejemplo `quemados`) que apunte a `C:\inetpub\quemados\sitio`. El `web.config` ya queda en esa carpeta.

### 4B. Servicio en un puerto

1. Corra `repo\servidor\instalar-servicio.cmd` una sola vez. Instala el servicio `QuemadosWeb` en `127.0.0.1:3050` y comprueba que responda.
2. Cree una carpeta **distinta** del sitio, por ejemplo `C:\inetpub\quemados\iis`, y copie ahí `repo\servidor\web-puerto.config` con el nombre `web.config`.
3. En IIS, apunte la aplicación a esa carpeta. Si cambió el puerto, cámbielo también en ese `web.config`.

Para probarlo sin instalar nada: `node repo\servidor\servidor.mjs --sitio C:\inetpub\quemados\sitio --puerto 3050`.

### 5. Programar la tarea

La tarea corre `servidor\actualizar-cifras.cmd` tres veces al día. En PowerShell como administrador (horas de Colombia: revise la zona horaria del servidor):

```
$accion = New-ScheduledTaskAction -Execute "C:\inetpub\quemados\repo\servidor\actualizar-cifras.cmd"
$horas = "07:23","18:23","20:23" | ForEach-Object { New-ScheduledTaskTrigger -Daily -At $_ }
Register-ScheduledTask -TaskName "Quemados - cifras INS" -Action $accion -Trigger $horas -User "NT AUTHORITY\NETWORK SERVICE"
```

La cuenta de la tarea necesita leer el repositorio y Python, y escribir en `sitio\comun` y en `repo\servidor\registro`. Instale Python «para todos los usuarios»; si no, defina la ruta completa en `PYTHON`. La tarea no reinicia el servicio ni IIS.

## Instalar en Linux con nginx

```
sudo git clone https://github.com/GeoGeeks/Quemados2026.git /opt/quemados-repo
sudo python3 /opt/quemados-repo/servidor/publicar.py --sitio /var/www/quemados
sudo python3 /opt/quemados-repo/servidor/tarea.py --sitio /var/www/quemados --siempre
```

La configuración de ejemplo está en `servidor/nginx.conf`. Para la tarea, con `sudo crontab -e` (hora de Colombia):

```
23 7,18,20 * * * /usr/bin/python3 /opt/quemados-repo/servidor/tarea.py --sitio /var/www/quemados
```

Fuera de diciembre y enero la tarea termina sin consultar.

## Comprobar

```
python servidor/comprobar.py --sitio RUTA_DEL_SITIO --url https://servidor.ejemplo.co/quemados/
```

Compara cada archivo con el publicado. No basta con ver un código 200: algunos servidores lo devuelven con una página genérica aunque el archivo no exista. Después, en el navegador:

- La portada muestra el total y «Cifras» carga el mapa.
- El botón «Compartir» copia el enlace.
- La tarea programada termina con código 0 y la `consulta` que muestra `comprobar.py` es de hoy (hora UTC).

## Publicar cambios y volver atrás

En Windows, `git pull` y luego `servidor\publicar.cmd`. En Linux, `git pull` y `python3 servidor/publicar.py --sitio RUTA_DEL_SITIO`; agregue `--direccion` si la usa.

Las cifras del servidor se conservan si son más nuevas. Con la forma B solo hay que reiniciar el servicio si cambió `servidor.mjs`. Para volver a una versión anterior, `git checkout` del commit bueno y publicar otra vez; luego `git switch main`.

## Si algo falla

El registro de la tarea está en `servidor/registro/tarea.log` y el del servicio, en `web.err.log` de esa misma carpeta. Si una corrida falla, la tarea termina con código 1 y el sitio sigue con las últimas cifras buenas. **Nadie recibe un aviso**: conecte ese código al monitoreo del servidor o revise la fecha de corte.

| Mensaje | Qué hacer |
|---|---|
| No se pudo consultar el INS | Revise la salida a internet o el proxy |
| El informe del INS cambió, o estructura inesperada | Cambió el tablero: hay que ajustar `datos/ins_fuente.py` |
| Ya hay otra corrida en curso | Espere. Un bloqueo de más de 30 minutos se retira solo |

## Apagar GitHub Pages

Solo cuando la nueva dirección esté comprobada: apague Pages en **Settings → Pages** y desactive «Actualizar y publicar» en **Actions**. El repositorio sigue siendo la fuente del código.

## Cada temporada

Cambie `ACTUAL` y `ANTERIOR` en `datos/actualizar.py`, y revise en `datos/construir.py` los textos con año, las cifras de animales y las historias.

## Responsables

Por definir: quién administra el servidor y quién atiende si las cifras dejan de actualizarse.
