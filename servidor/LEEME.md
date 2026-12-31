# Poner el sitio en un servidor propio

El sitio son archivos estáticos. El servidor hace dos cosas: publica una carpeta y corre una tarea que trae las cifras del INS. No hay base de datos ni claves.

## Qué necesita

| Qué | Detalle |
|---|---|
| Servidor web | Windows con IIS y **HTTPS** (sin él no funciona «Compartir») |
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

### 3. Correr el script

Un solo script, en una consola como administrador. Publica el sitio, trae las cifras y, con la opción `puerto`, instala el servicio:

```
repo\servidor\desplegar.cmd            forma A
repo\servidor\desplegar.cmd puerto     forma B
```

### 4A. Carpeta en IIS

En el Administrador de IIS, agregue una aplicación (por ejemplo `quemados`) que apunte a `C:\inetpub\quemados\sitio`. El `web.config` ya queda en esa carpeta.

### 4B. Servicio en un puerto

1. El script ya dejó el servicio `QuemadosWeb` en `127.0.0.1:3050`.
2. Cree una carpeta **distinta** del sitio, por ejemplo `C:\inetpub\quemados\iis`, y copie ahí `repo\servidor\web-puerto.config` con el nombre `web.config`.
3. En IIS, apunte la aplicación a esa carpeta. Si cambió el puerto, cámbielo también en ese `web.config`.

Para probarlo sin instalar nada: `node repo\servidor\servidor.mjs --sitio C:\inetpub\quemados\sitio --puerto 3050`.

### 5. Programar la tarea

La tarea corre `servidor\actualizar-cifras.cmd` tres veces al día. En PowerShell como administrador, con las rutas reales (horas de Colombia: revise la zona con `Get-TimeZone`):

```
$sitio = "C:\inetpub\quemados\sitio"
$repo  = "C:\inetpub\quemados\repo"

icacls "$sitio\comun" /grant "*S-1-5-20:(OI)(CI)M"
icacls "$repo\servidor\registro" /grant "*S-1-5-20:(OI)(CI)M"

$accion  = New-ScheduledTaskAction -Execute "`"$repo\servidor\actualizar-cifras.cmd`""
$horas   = "07:23","18:23","20:23" | ForEach-Object { New-ScheduledTaskTrigger -Daily -At $_ }
$cuenta  = New-ScheduledTaskPrincipal -UserId "S-1-5-20" -LogonType ServiceAccount
$ajustes = New-ScheduledTaskSettingsSet -StartWhenAvailable
Register-ScheduledTask -TaskName "Quemados - cifras INS" -Action $accion -Trigger $horas -Principal $cuenta -Settings $ajustes
```

`S-1-5-20` es la cuenta «Servicio de red», con el mismo código en cualquier idioma de Windows. Necesita leer el repositorio y Python, y escribir en las dos carpetas de `icacls`. La carpeta `registro` aparece al correr el script por primera vez. Instale Python «para todos los usuarios»; si no, defina la ruta completa en `PYTHON`. La tarea no reinicia el servicio ni IIS.

Para probarla (debe salir `0` y una línea nueva de «Cifras al día»):

```
Start-ScheduledTask -TaskName "Quemados - cifras INS"
Start-Sleep 60
(Get-ScheduledTaskInfo -TaskName "Quemados - cifras INS").LastTaskResult
Get-Content "$repo\servidor\registro\tarea.log" -Tail 3 -Encoding UTF8
```

Fuera de diciembre y enero la tarea termina sin consultar.

### Si el sitio se copió a mano

Si copiaron el contenido de `web` a una carpeta de IIS sin usar `desplegar.cmd`, la tarea funciona igual. Cree `servidor\local.cmd` con `SITIO` (la carpeta que contiene `index.html`) y `PYTHON`, corra una vez `servidor\actualizar-cifras.cmd` y siga con el paso 5.

## Comprobar

```
python servidor/comprobar.py --sitio RUTA_DEL_SITIO --url https://servidor.ejemplo.co/quemados/
```

Compara cada archivo con el publicado. No basta con ver un código 200: algunos servidores lo devuelven con una página genérica aunque el archivo no exista. Después, en el navegador:

- La portada muestra el total y «Cifras» carga el mapa.
- El botón «Compartir» copia el enlace.
- La tarea programada termina con código 0 y la `consulta` que muestra `comprobar.py` es de hoy (hora UTC).

## Publicar cambios y volver atrás

En Windows, `git pull` y otra vez `servidor\desplegar.cmd`, con `puerto` si usa la forma B.

Las cifras del servidor se conservan si son más nuevas. Para volver a una versión anterior, `git checkout` del commit bueno y publicar otra vez; luego `git switch main`.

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
