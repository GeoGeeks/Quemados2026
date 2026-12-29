"""Arma las seis páginas del sitio con el mismo encabezado y pie. Uso: python3 construir.py
Las cifras del INS nunca se escriben aquí: van como data-v y las llena comun.js desde datos.json.
Las demás cifras (animales) son fijas, con fecha y enlace a su fuente al lado."""
import re, time
from pathlib import Path
AQUI = Path(__file__).resolve().parent.parent / "web"
Q = str(int(time.time()))
DIRECCION = "https://geogeeks.github.io/Quemados2026/"   # dirección pública del sitio, con barra al final: la usa la imagen que sale al compartir
v = lambda k: f'<span data-v="{k}"></span>'
F = {"ins": ("INS, tablero de vigilancia", "https://portalsivigila.ins.gov.co/Paginas/datos.aspx?cod=357"),
     "colninos": ("El Colombiano", "https://www.elcolombiano.com/colombia/ninos-muerte-polvora-diciembre-alertas-KB44897508"),
     "vang": ("Vanguardia", "https://www.vanguardia.com/colombia/2026/12/16/dos-ninos-han-muerto-por-ingerir-polvora-en-colombia/"),
     "publi": ("Publimetro", "https://www.publimetro.co/barranquilla/2026/12/10/el-castigo-que-pidio-directora-del-icbf-a-padres-de-ninos-intoxicados-con-fosforo-blanco-en-colombia/"),
     "diario": ("El Diario", "https://www.eldiario.com.co/noticias/colombia/colombia-registra-589-lesionados-por-polvora-193-son-menores-de-edad-y-dos-ninos-murieron/"),
     "colfauna": ("El Colombiano", "https://www.elcolombiano.com/medellin/polvora-deja-diesciseis-animales-salvajes-muertos-en-antioquia-2026-NM44956920"),
     "lafm": ("La FM", "https://www.lafm.com.co/actualidad/polvora-antioquia-cornare-medellin-area-metropolitana-diciembre-fauna-animales-proteccion-420461"),
     "velitas": ("IDPYBA, Alcaldía de Bogotá", "https://bogota.gov.co/mi-ciudad/ambiente/2026-12/reporte-de-animales-afectados-por-polvora-en-noche-de-velitas-bogota"),
     "luna": ("Alcaldía de Bogotá", "https://bogota.gov.co/mi-ciudad/ambiente/luna-la-perrita-que-murio-por-afectaciones-de-la-polvora-en-bogota"),
     "cuidar": ("Alcaldía de Bogotá", "https://bogota.gov.co/mi-ciudad/ambiente/2026-11/perros-gatos-y-fauna-silvestre-victimas-silenciosas-de-polvora-2026"),
     "tubarco": ("TuBarco", "https://tubarco.news/cali-ya-reporta-mas-de-80-animales-afectados-por-polvora-23/"),
     "ley": ("Ley 2224 de 2022", "https://www.alcaldiabogota.gov.co/sisjur/normas/Norma1.jsp?i=125086"),
     "policia": ("Policía Nacional", "https://www.policia.gov.co/noticia/conozca-las-recomendaciones-para-evitar-lesiones-por-polvora"),
     "rcn": ("Secretaría de Salud de Bogotá, vía RCN", "https://www.noticiasrcn.com/salud-y-bienestar/lo-que-no-debe-hacer-en-caso-de-sufrir-una-quemadura-por-polvora-783088"),
     "animalesbog": ("IDPYBA", "https://www.animalesbog.gov.co/")}
def e(k, t=None): return f'<a href="{F[k][1]}" target="_blank" rel="noopener">{t or F[k][0]}</a>'
def fu(*ks, nota=""): return f'<p class="fu">Fuente{"s" if len(ks) > 1 else ""}: {", ".join(e(*k) if isinstance(k, tuple) else e(k) for k in ks)}{". " + nota if nota else ""}</p>'
NAV = [("cifras", "Cifras"), ("historias", "Historias"), ("impacto", "Impacto"), ("prevencion", "Qué hacer"), ("acerca", "Acerca")]

INICIO = f'''<canvas id="c" aria-hidden="true"></canvas><main id="main">
<section class="p portada" data-e="inicio"><img src="img/portada.jpg" alt="" fetchpriority="high"><div class="t"><h1>Diciembre<br>en <em>cenizas</em></h1><p>Entre el 1 de diciembre y el {v("corte")}, el Instituto Nacional de Salud registró <b data-v="total"></b> casos de lesiones por pólvora. Aquí, cada brasa es un caso.</p><p class="baja">Baje para verlos</p></div></section>
<section class="p" data-e="mapa"><div class="t"><h2>En {v("nmun")} municipios</h2><p>{v("top1")}. {v("top2")}. {v("top3")}. En {v("unos")} municipios hay un solo caso.</p><p><a class="ir" href="cifras.html">Buscar mi municipio</a></p></div></section>
<section class="p arriba" data-e="dias"><div class="t"><h2>Dos días suman <em data-v="velitas"></em></h2><p>{v("d7")} casos el 7 de diciembre, Noche de las Velitas, y {v("d8")} el 8. Son el {v("velitasP")} del total.</p></div></section>
<section class="p" data-e="edades"><div class="t"><h2><span class="n" data-v="menores"></span>menores de 18 años</h2><p>{v("alcM")} estaban en compañía de un adulto bajo efecto del alcohol.</p><p class="oculto" id="tedades"></p></div></section>
<section class="p" data-e="actividad"><div class="t"><h2><span class="n" data-v="mirando"></span>eran observadores</h2><p>Son el {v("mirandoP")} de los casos. En el {v("manipP")}, la actividad fue la manipulación.</p></div></section>
<section class="p silencio" data-e="fosforo"><div class="t"><h2>Dos luces aparte</h2><p><b data-v="fosQ"></b> Murieron por intoxicación con fósforo blanco. El INS lleva esa cuenta en otra página del tablero; en la de lesiones registra {v("cero")} muertes.</p><p><a class="ir" href="historias.html">Leer sus historias</a></p></div></section>
<section class="p animales" data-e="animales"><img src="img/gato.jpg" alt="Ilustración de un gato con una pata vendada" loading="lazy"><div class="t"><h2>Los animales no están en esa cuenta</h2><p>No encontramos un registro nacional público. Hay conteos locales, con métodos distintos, que no se suman.</p>
<dl><div><dt>75</dt><dd>silvestres afectados en Antioquia, al menos. Murieron 16. {e("colfauna")}, 16 de diciembre.</dd></div><div><dt>≈ 350</dt><dd>reportes en Bogotá por la Noche de Velitas. {e("velitas", "IDPYBA")}, 8 de diciembre.</dd></div><div><dt>87</dt><dd>reportados en Cali antes de Velitas. Conexión Animal, vía {e("tubarco")}, 1 de diciembre.</dd></div></dl></div></section>
<section class="p arriba final" data-e="falta" id="falta"><div class="t"><h2>La temporada pasada,<br><em>desde el {v("manana")}</em></h2><p>Los círculos vacíos son los <b data-v="falta"></b> casos que el INS registró desde ese día hasta el 16 de enero. {v("ene")}</p><p class="bot"><a class="boton" href="prevencion.html">Qué hacer</a><button class="ir" id="comparte">Compartir</button></p></div></section>
</main>'''

CIFRAS = f'''<main id="main"><h1 class="oculto">Cifras por municipio</h1><div class="app">
<div id="mapa" role="application" aria-label="Mapa de casos por municipio. También puede usar el buscador o la lista."></div><p id="falla" hidden>No se pudo cargar el mapa. El buscador, la lista y los datos siguen funcionando.</p>
<div class="panel"><label for="busca">¿Y en mi municipio?</label><div class="combo"><input id="busca" type="text" role="combobox" aria-expanded="false" aria-controls="ops" aria-autocomplete="list" autocomplete="off" spellcheck="false" placeholder="Escriba un lugar"><button id="todo" hidden aria-label="Volver a todo el país">✕</button><ul id="ops" role="listbox" aria-label="Lugares" hidden></ul></div><div id="ficha" aria-live="polite"></div></div>
<div class="modo" role="group" aria-label="Qué muestra el mapa"><button data-m="n" aria-pressed="true">Esta temporada</button><button data-m="ant" aria-pressed="false">La pasada completa</button><button data-m="dif" aria-pressed="false">Qué cambió</button></div>
<div class="leyenda" id="leyenda"></div>
<div class="lista"><div class="pes" role="group" aria-label="Agrupar la lista"><button data-g="dep" aria-pressed="true">Departamentos</button><button data-g="mun" aria-pressed="false">Municipios</button></div><ol id="rank" tabindex="0" aria-label="Lista ordenada"></ol></div>
<div class="serie"><div class="cab"><h2 id="tserie"></h2><p class="ley"><span class="a">Esta temporada</span><span class="b">La temporada pasada</span></p></div><div id="graf"></div></div></div>
<section class="bl"><h2>Quiénes son</h2><p class="intro">Solo a escala nacional: con pocos casos, estos detalles podrían señalar a alguien.</p><div class="cuatro" id="quien"></div></section>
<section class="bl osc"><h2>Cómo leer estos datos</h2><div class="dos"><div><h3>El punto es un municipio</h3><p>Marca el municipio que figura en el registro, que puede no ser el lugar del accidente. Crece con el número de casos.</p><h3>Son conteos, no tasas</h3><p>No tienen en cuenta cuántas personas viven en cada lugar. No sirven para decir dónde hay más riesgo.</p></div><div><h3>Las cifras cambian</h3><p>El INS advierte que son preliminares y pueden variar por ajustes en la notificación. La fecha de cada caso es la de inicio de síntomas.</p><h3>Los distritos van con su departamento</h3><p>El tablero del INS los lista aparte: aquí Barranquilla suma en Atlántico y Cali en Valle del Cauca. Bogotá va sola.</p></div></div>
<details><summary>Ver los casos por día en una tabla</summary><div id="tabla"></div></details><details><summary>Ver todos los municipios en una tabla</summary><div id="tablam"></div></details>{fu("ins", nota=f"Boletín {v('boletin')}, corte del {v('corteA')}, {v('hora')}")}</section></main>'''

HIST = f'''<main id="main" class="hist">
<section class="cabeza"><h1>Detrás de<br>cada número</h1><p>Cinco historias de personas y animales. Cada una dice de dónde sale.</p></section>
<section class="h luces"><div class="dosl" aria-hidden="true"><i></i><i></i></div><div class="tx"><p class="lu">Bogotá y Soledad, Atlántico. Diciembre de 2026</p><h2>Ella tenía siete años. Él tenía ocho.</h2><p>Según los reportes, ingirieron pólvora que habrían encontrado en espacios públicos: ella un tote, él un traqui-traqui. Los síntomas del niño se confundieron al principio con una virosis.</p><p>Murieron por intoxicación con fósforo blanco. No publicamos sus nombres.</p>{fu("ins", "colninos", "vang")}</div></section>
<section class="h"><img src="img/persona.jpg" alt="Ilustración de un hombre con la mano vendada que baja la mirada" loading="lazy"><div class="tx"><p class="lu">Colombia. Temporada 2026-2027</p><h2>{v("mirando")} eran observadores</h2><p>En el {v("mirandoP")} de los casos, el INS registra la actividad como «Observador», una categoría distinta de «Manipulación».</p>{fu("ins", nota=f"Corte del {v('corteA')}")}</div></section>
<section class="h alc"><div class="pts" id="alcohol" role="img" aria-label="Un punto por cada menor lesionado. Los encendidos estaban con un adulto bajo efecto del alcohol."></div><div class="tx"><p class="lu">Colombia. Temporada 2026-2027</p><h2>{v("alcM")} menores estaban con un adulto bajo efecto del alcohol</h2><p>Son parte de los {v("menores")} menores lesionados. Entre los {v("adultos")} mayores de edad, {v("alcA")} estaban bajo efecto del alcohol.</p>{fu("ins", nota=f"Corte del {v('corteA')}")}</div></section>
<section class="h"><img src="img/compania.jpg" alt="Ilustración de un perro junto a la mano vendada de una persona" loading="lazy"><div class="tx"><p class="lu">Fontibón, Bogotá. Noche de Velitas de 2024</p><h2>Luna no pudo dormir esa noche</h2><p>Era una perrita que usaba silla de ruedas. Mientras sonaba la pólvora, empezó a tener síntomas que le impedían respirar y dormir.</p><p>«Al verla en ese estado tomamos la decisión de dejarla ir», contó su dueña.</p>{fu("luna", nota="La ilustración no es de Luna")}</div></section>
<section class="h izq"><img src="img/ave.jpg" alt="Ilustración de una mujer y un ave de plumaje rojo" loading="lazy"><div class="tx"><p class="lu">Antioquia. Diciembre de 2026</p><h2>16 animales silvestres murieron</h2><p>Hacen parte de al menos 75 afectados, según las autoridades ambientales. Trece murieron en el Valle de Aburrá y tres en jurisdicción de Corantioquia.</p><p>Las autoridades advierten que podrían ser más: muchos no se encuentran o no llegan a los registros.</p>{fu("colfauna", "lafm", nota="16 de diciembre")}</div></section></main>'''

IMP = f'''<main id="main">
<section class="cabeza"><h1>Lo que deja<br>la pólvora</h1></section>
<section class="bl les"><div><h2>En las personas</h2><p class="intro">Cada punto es uno de los {v("total")} casos. Elija una lesión para encenderlos. Un caso puede tener varias.</p><div id="lesiones" role="group" aria-label="Lesiones"></div></div><div class="fig"><canvas id="campo" role="img" aria-label=""></canvas><p id="pie" aria-live="polite"></p></div></section>
<section class="bl osc"><div class="trio"><div><p class="gr" data-v="hospital"></p><p>casos hospitalizados, el {v("hospitalP")}.</p></div><div><p class="gr" data-v="alcA"></p><p>mayores de edad bajo efecto del alcohol, el {v("alcAP")} de los adultos.</p></div><div><p class="gr" data-v="cero"></p><p>muertes por lesiones. Las {v("fosN")} por fósforo blanco se cuentan aparte, entre {v("fosC")} intoxicaciones.</p></div></div>
<h3 class="tg">Grado de la quemadura</h3><p class="intro">Entre los <span id="ngrado"></span> casos con grado registrado.</p><div id="grado"></div>{fu("ins", nota=f"Corte del {v('corteA')}. Datos preliminares")}</section>
<section class="bl ani"><h2>En los animales</h2><p class="intro">El INS vigila lesiones en personas. Para los animales no encontramos un registro nacional público, solo estos conteos locales. Usan métodos distintos: no se suman ni se comparan.</p><div class="tresan" id="animales">
<div data-g="16:x,59:a"><h3>Antioquia</h3><div class="pts"></div><p><b>Al menos 75 silvestres afectados.</b> Los 16 vacíos murieron. Aparte, 11 animales de compañía con alteraciones.</p>{fu("colfauna", "lafm", nota="Autoridades ambientales, 16 de diciembre")}</div>
<div data-g="245:a,49:c,56:b"><h3>Bogotá</h3><div class="pts"></div><p><b>Cerca de 350 reportes por la Noche de Velitas.</b> El 70 % fueron perros y el 14 %, aves, en claro.</p>{fu("velitas", nota="Reportes ciudadanos, 8 de diciembre")}</div>
<div data-g="54:a,23:c,10:b"><h3>Cali</h3><div class="pts"></div><p><b>87 reportados, antes de Velitas.</b> 54 aparecieron desorientados y 23, en claro, seguían extraviados.</p>{fu("tubarco", nota="Campaña ciudadana de Conexión Animal, 1 de diciembre")}</div></div></section></main>'''

def pasos(t, l, i): return f'<section id="{i}"><h2>{t}</h2><ol>' + "".join(f"<li><p>{a}</p><small>{b}</small></li>" for a, b in l) + "</ol></section>"
PREV = f'''<main id="main" class="prev"><section class="cabeza"><h1>Qué hacer</h1><p>Estos pasos no reemplazan la atención médica. Si alguien está herido, vaya primero a urgencias.</p><nav class="atajos" aria-label="En esta página"><a href="#quemadura">Una quemadura</a><a href="#boca">Un niño la ingirió</a><a href="#animales">Tengo animales</a><a href="#antes">Para prevenir</a></nav></section>
<div class="guia">{pasos("Si hay una quemadura", [("Vaya de inmediato a urgencias, aunque parezca mínima.", e("policia")), ("No ponga hielo, aceite, crema dental ni café.", e("policia")), ("No rompa las ampollas.", e("policia") + ", " + e("rcn")), ("No use algodón, esparadrapo ni microporo. Cúbrala con un paño limpio o una gasa mojada.", e("rcn"))], "quemadura")}
{pasos("Si un niño se llevó pólvora a la boca", [("Llévelo ya a urgencias. No espere a que tenga síntomas.", "Ministerio de Salud, vía " + e("diario")), ("No use remedios caseros ni lo automedique.", "Secretaría de Salud de Barranquilla, vía " + e("publi")), ("No se confíe si mejora: hacia las 72 horas pueden aparecer daños severos.", e("publi")), ("Los triquitraques pueden contener fósforo blanco, que es tóxico.", e("publi"))], "boca")}
{pasos("Si vive con animales", [("Cierre puertas y ventanas para que no huyan.", e("cuidar")), ("Identifique antes un lugar seguro.", e("cuidar")), ("No los deje solos mientras suenan los estallidos.", e("cuidar")), ('En Bogotá, para una urgencia animal, llame al <a href="tel:123">123</a>.', e("animalesbog"))], "animales")}
{pasos("Para prevenir", [("Que los niños no recojan ni se lleven a la boca artefactos, aunque parezcan inofensivos o estén abandonados.", "Autoridades sanitarias, vía " + e("colninos")), ("No guarde pólvora en la casa.", e("policia")), ("Los menores de edad y las personas en estado de embriaguez no pueden manipular pólvora. Lo prohíbe la ley.", e("ley"))], "antes")}</div>
<p class="acc"><button class="boton" onclick="print()">Imprimir esta hoja</button><button class="ir" id="comparte">Compartir</button></p></main>'''

def fila(q, f_, c): return f"<tr><th scope='row'>{q}</th><td>{f_}</td><td>{c}</td></tr>"
ACERCA = f'''<main id="main" class="ace"><section class="cabeza"><h1>De dónde sale<br>cada dato</h1><p>Las cifras de personas son del Instituto Nacional de Salud. Las de animales, las historias y las recomendaciones vienen de otras fuentes. Están todas aquí, con enlace.</p></section>
<section class="bl"><h2>Fuentes</h2><div class="rueda"><table><thead><tr><th scope="col">Qué</th><th scope="col">Fuente</th><th scope="col">Cuándo</th></tr></thead><tbody>
{fila("Casos, edades, lesiones, actividad y artefactos", e("ins"), f"Boletín {v('boletin')}, corte del {v('corteA')}, {v('hora')}")}
{fila("Muertes por fósforo blanco", e("ins") + ", página «Fósforo - Metanol»", "El mismo corte")}
{fila("Los dos niños", e("colninos") + " y " + e("vang"), "Diciembre de 2026")}
{fila("Fauna silvestre en Antioquia", "Autoridades ambientales, vía " + e("colfauna") + " y " + e("lafm"), "16 de diciembre de 2026")}
{fila("Animales en Bogotá", e("velitas") + ", con reportes ciudadanos", "8 de diciembre de 2026")}
{fila("Animales en Cali", "Campaña ciudadana de Conexión Animal, vía " + e("tubarco"), "1 de diciembre de 2026")}
{fila("Luna", e("luna"), "Ocurrió en diciembre de 2024. Publicado el 5 de enero de 2025")}
{fila("Quemaduras", e("policia") + " y " + e("rcn"), "Consultado en diciembre de 2026")}
{fila("Ingestión de pólvora", "Ministerio de Salud, vía " + e("diario") + "; Secretaría de Salud de Barranquilla, vía " + e("publi") + "; " + e("colninos"), "Diciembre de 2026")}
{fila("Cuidado de animales", e("cuidar") + " y " + e("animalesbog"), "Consultado en diciembre de 2026")}
{fila("La ley", e("ley"), "Vigente al consultarla")}
{fila("Límites del mapa", "DANE, Marco Geoestadístico Nacional", "Versión 2021")}
{fila("Mapa base", "Esri y sus colaboradores, citados en el mapa", "")}</tbody></table></div></section>
<section class="bl osc"><div class="dos"><div><h2>Lo que calculamos</h2><p>Con los datos del INS sumamos los municipios con casos, los que tienen uno solo, los totales por departamento, los días 7 y 8 de diciembre y lo que siguió en la temporada pasada. También sacamos los porcentajes y la diferencia entre temporadas a la misma fecha.</p><p>El conteo nacional de la temporada pasada incluye {v("exterior")} casos del exterior, que no aparecen en el mapa.</p><h2>Lo que no mostramos</h2><p>Nombres de víctimas. Tampoco las fechas de los lugares con menos de 10 casos, porque podrían señalar a alguien.</p></div>
<div><h2>Las imágenes</h2><p>La portada y las ilustraciones se hicieron con inteligencia artificial. No muestran hechos ni víctimas reales. En la animación, la posición de los puntos dentro de cada municipio es ilustrativa.</p><h2>El proyecto</h2><p>Lo hicieron Esri Colombia y GeoGeeks. No es una publicación del INS. Última consulta al tablero: {v("consulta")}</p></div></div></section></main>'''

T = {"index": ("Diciembre en cenizas", "Las personas y los animales que lastima la pólvora en Colombia.", INICIO, "inicio.js", None),
     "cifras": ("Cifras", "Busque su municipio y compárelo con la temporada pasada.", CIFRAS, "cifras.js", "historias"),
     "historias": ("Historias", "Cinco historias de personas y animales, con sus fuentes.", HIST, "paginas.js", "impacto"),
     "impacto": ("Impacto", "Qué lesiones deja la pólvora en las personas y cuántos animales han sido reportados.", IMP, "paginas.js", "prevencion"),
     "prevencion": ("Qué hacer", "Qué hacer ante una quemadura, si un niño ingiere pólvora y cómo cuidar a los animales.", PREV, "paginas.js", "acerca"),
     "acerca": ("Acerca", "Fuentes, cálculos y límites de los datos.", ACERCA, "paginas.js", None)}
NUEVO = {}   # todo se arma en memoria y se escribe al final: si algo falla, el sitio queda como estaba
for k, (t, d, cuerpo, js, sig) in T.items():
    nav = "".join(f'<a href="{a}.html"{" aria-current=page" if a == k else ""}>{b}</a>' for a, b in NAV)
    arc = '<link rel="stylesheet" href="https://js.arcgis.com/5.2.13/@arcgis/core/assets/esri/themes/dark/main.css">' if k == "cifras" else ""
    sigue = f'<div class="sigue"><a href="{sig}.html"><small>Siguiente</small><span>{dict(NAV)[sig]}</span></a></div>' if sig else ""
    titulo = t if k == "index" else f"{t} · Diciembre en cenizas"
    html = f'''<!DOCTYPE html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0b0908"><title>{titulo}</title><meta name="description" content="{d}"><meta property="og:title" content="{titulo}"><meta property="og:description" content="{d}"><meta property="og:image" content="{DIRECCION}img/portada.jpg"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230b0908'/%3E%3Ccircle cx='16' cy='16' r='7' fill='%23ff6a3d'/%3E%3C/svg%3E">
<link rel="stylesheet" href="fuentes/fuentes.css?v={Q}">{arc}<link rel="stylesheet" href="sitio.css?v={Q}"></head><body class="{k}">
<a class="salta" href="#main">Saltar al contenido</a><header class="top"><a class="marca" href="index.html">Diciembre<br>en cenizas</a><button id="menu" aria-expanded="false" aria-controls="nav">Menú</button><nav id="nav" aria-label="Principal">{nav}</nav></header>
{cuerpo}
{sigue}<footer class="pie"><p>Personas: datos preliminares del INS, corte del {v("corte")}. Animales, historias y recomendaciones: <a href="acerca.html">otras fuentes</a>. Imágenes hechas con IA.</p><p>Esri Colombia y GeoGeeks</p></footer>
{'<script type="module" src="https://js.arcgis.com/5.2.13/"></script>' if arc else ""}<script type="module" src="{js}?v={Q}"></script></body></html>'''
    NUEVO[AQUI / f"{k}.html"] = html.encode("utf-8")
for f in ("base.js", "inicio.js", "cifras.js", "paginas.js"):
    p = AQUI / f
    NUEVO[p] = re.sub(r"\?v=\w+", f"?v={Q}", p.read_text(encoding="utf-8")).encode("utf-8")
for p, b in NUEVO.items():
    tmp = p.with_name(p.name + ".tmp"); tmp.write_bytes(b); tmp.replace(p)
print("listo", Q)
