# Poner el sitio en un servidor propio

El sitio son archivos estáticos. El servidor hace dos cosas: publica una carpeta y corre una tarea que trae las cifras del INS. No hay base de datos ni claves.

## Qué necesita

| Qué | Detalle |
|---|---|
| Servidor web | IIS, nginx o Apache, con **HTTPS** (sin él no funciona «Compartir») |
| Python | 3.9 o posterior, sin paquetes adicionales |
| Salida a internet del servidor | `wabi-south-central-us-api.analysis.windows.net` (INS), puerto 443. Si aparece un municipio nuevo, también `gis.audubon.org`; sin él, el punto queda en el centro de su departamento |
| Salida de quien visita | `js.arcgis.com`, `static.arcgis.com`, `services.arcgisonline.com` |
| Proxy | Si la red lo exige, defina `HTTPS_PROXY` para la cuenta que corre la tarea |

Use dos carpetas separadas: el **repositorio** (no se publica) y el **sitio** (la única que ve el servidor web).

## Instalar en Windows con IIS

En PowerShell como administrador. Cambie las rutas si hace falta.

```
cd C:\sitios
git clone https://github.com/GeoGeeks/Quemados2026.git quemados-repo
python quemados-repo\servidor\publicar.py --sitio C:\sitios\quemados --iis
python quemados-repo\servidor\tarea.py --sitio C:\sitios\quemados --siempre
```

1. En el Administrador de IIS, cree un sitio o una aplicación que apunte a `C:\sitios\quemados`.
2. Programe la tarea. Las horas son de Colombia: revise la zona horaria del servidor.

```
$py = (Get-Command python).Source
$accion = New-ScheduledTaskAction -Execute $py -Argument "C:\sitios\quemados-repo\servidor\tarea.py --sitio C:\sitios\quemados"
$horas = "07:23","18:23","20:23" | ForEach-Object { New-ScheduledTaskTrigger -Daily -At $_ }
Register-ScheduledTask -TaskName "Quemados - cifras INS" -Action $accion -Trigger $horas -User "NT AUTHORITY\NETWORK SERVICE"
```

La cuenta de la tarea necesita leer el repositorio y Python, y escribir en `quemados\comun` y en `quemados-repo\servidor\registro`. Instale Python «para todos los usuarios»: si no, esa cuenta no lo encuentra.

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

- La portada muestra el total y «Cifras» carga el mapa.
- `comun/datos.json` abre en el navegador y su `consulta` es de hoy (hora UTC).
- El botón «Compartir» copia el enlace.
- La tarea programada termina con código 0.

## Cambiar la dirección pública

En `datos/construir.py`, cambie `DIRECCION` por la nueva, con barra al final. Corra `python3 datos/construir.py`, suba el cambio y publique.

## Publicar cambios y volver atrás

```
git pull
python3 servidor/publicar.py --sitio RUTA_DEL_SITIO
```

En IIS agregue `--iis`. Las cifras del servidor se conservan si son más nuevas. Para volver a una versión anterior, `git checkout` del commit bueno y publicar otra vez; luego `git switch main`.

## Si algo falla

El registro está en `servidor/registro/tarea.log`. Si una corrida falla, la tarea termina con código 1 y el sitio sigue con las últimas cifras buenas. **Nadie recibe un aviso**: conecte ese código al monitoreo del servidor o revise la fecha de corte.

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
