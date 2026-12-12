"""Genera las páginas de consultoriosenventaslp.mx desde un mismo molde.

Uso:  python construir.py

Cabecera, pie, botones y metadatos salen de aquí: cambiar el menú o el pie
es cambiarlo UNA vez. Cada página es una carpeta con su index.html, para
tener direcciones limpias (/hospital/, /venta-y-promociones/…) que es lo que mejor
posiciona en Google.

Los dos destinos de todos los botones están en assets/js/enlaces.js.
"""
from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).parent
DOMINIO = "https://consultoriosenventaslp.mx"
HOY = "2026-11-06"

MENU = [
    ("/", "Inicio"),
    # CEO 2026-10-11: primero Consultorios, luego Hospital.
    ("/consultorios/", "Consultorios"),
    ("/hospital/", "Hospital"),
    ("/ubicacion/", "Ubicación"),
    # CEO 2026-11-06: fuera «preventa»; la página pasa a «Venta y promociones»
    # (la vieja /preventa/ redirige aquí, ver REDIRECCIONES).
    ("/venta-y-promociones/", "Venta y promociones"),
    ("/red-50-doctors/", "La red 50 Doctors"),
    ("/noticias/", "Noticias"),
    ("/preguntas-frecuentes/", "Preguntas frecuentes"),
]

# CEO 2026-10-11: «pon enlaces a Instagram y Facebook en todos lados». Las
# cuentas del desarrollo de SLP (la de Instagram, comprobada; la de Facebook,
# por el id de su página, que no depende del nombre corto).
INSTAGRAM = "https://www.instagram.com/consultoriosenventa.slp/"
FACEBOOK = "https://www.facebook.com/1326223403898883"

ICONO_IG = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 2.2c3.2 0 3.6 0 4.8.1 1.2.1 1.8.2 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.4 1.1.4 2.2.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 1.2-.2 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1.1.4-2.2.4-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-1.2-.1-1.8-.2-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.4-1.1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8c.1-1.2.2-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1.1-.4 2.2-.4C8.4 2.2 8.8 2.2 12 2.2Zm0 4.9a4.9 4.9 0 1 0 0 9.8 4.9 4.9 0 0 0 0-9.8Zm0 8.1a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4Zm5.1-9.4a1.15 1.15 0 1 0 0 2.3 1.15 1.15 0 0 0 0-2.3Z"/></svg>'
ICONO_FB = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.5c0-.9.3-1.6 1.6-1.6h1.7V4.1c-.3 0-1.3-.1-2.5-.1-2.5 0-4.1 1.5-4.1 4.2v2.4H7.4v3.2h2.8V22h3.3Z"/></svg>'


def redes(clase: str = "redes") -> str:
    return (f'<span class="{clase}">'
            f'<a href="{INSTAGRAM}" target="_blank" rel="noopener" aria-label="Instagram de 50 Doctors SLP">{ICONO_IG}<span>Instagram</span></a>'
            f'<a href="{FACEBOOK}" target="_blank" rel="noopener" aria-label="Facebook de 50 Doctors SLP">{ICONO_FB}<span>Facebook</span></a>'
            '</span>')

DIRECCION = "Av. Paseo de los Horizontes 500, San Luis Potosí"

# CEO 2026-10-11: «tenemos que poner la oficina y dónde está el hospital, que
# es más adelante; que quede muy claro en el mapa». Son DOS sitios:
#  · el TERRENO del hospital (número oficial 500, Fracc. Lomas del Lago, según
#    el contrato de promesa), donde se construye la torre;
#  · la OFICINA de ventas, en el 418, planta baja del edificio de Habi.
# Los mapas son de Google y buscan el sitio por su dirección o por su nombre en
# Google (el del hospital, «Hospital 50 Doctors», lo da por bueno el CEO).
HOSPITAL = {
    "nombre": "Hospital 50 Doctors",
    "direccion": "Av. Paseo de los Horizontes 500, Fracc. Lomas del Lago, San Luis Potosí",
    "lat": None, "lng": None,
    # El punto de Google «Hospital 50 Doctors», que el CEO da por bueno.
    "google": "Hospital 50 Doctors, Paseo de los Horizontes, San Luis Potosí",
}
OFICINA = {
    "nombre": "Oficina de ventas",
    "direccion": "Paseo de los Horizontes 418 (planta baja, edificio Habi), Horizontes, 78183 San Luis Potosí",
    # La dirección tal como la da su ficha de Google (la del edificio de Habi).
    # El código 5X93+8P, convertido a mano, caía en otra zona: no se usa.
    "lat": None, "lng": None,
    "google": "5X93+8P San Luis Potosí, S.L.P.",
}


def _maps(lugar: dict) -> str:
    """Enlace «Cómo llegar» de Google Maps."""
    from urllib.parse import quote
    return "https://www.google.com/maps/dir/?api=1&destination=" + quote(lugar["google"])


def _embed(lugar: dict) -> str:
    """Mapa de Google insertable (sin clave): UNA marca por mapa."""
    from urllib.parse import quote
    return f"https://www.google.com/maps?q={quote(lugar['google'])}&z=16&output=embed"


def _ruta() -> str:
    """De la oficina al hospital: enseña que está más adelante en la avenida."""
    from urllib.parse import quote
    return ("https://www.google.com/maps/dir/?api=1&origin=" + quote(OFICINA["google"])
            + "&destination=" + quote(HOSPITAL["google"]))


def cabecera(ruta: str) -> str:
    enlaces = "\n".join(
        f'      <a href="{h}"{" aria-current=\"page\"" if h == ruta else ""}>{t}</a>'
        for h, t in MENU[1:]
    )
    return f"""<div class="barra-dominio">
  <div class="contenedor barra-dominio__fila">
    <a href="/" class="barra-dominio__nombre">consultoriosenventa<strong>SLP</strong>.mx</a>
    <span class="barra-dominio__lema">Consultorios médicos en venta · Torre con hospital · San Luis Potosí</span>
    {redes("redes redes--barra")}
  </div>
</div>
<header class="cabecera">
  <div class="contenedor cabecera__fila">
    <a href="/" class="marca" aria-label="50 Doctors SLP, inicio">
      <img src="/assets/img/logo.png" alt="50 Doctors Hospital San Luis Potosí" width="190" height="53">
    </a>
    <nav class="menu" aria-label="Secciones">
{enlaces}
    </nav>
    <a class="boton boton--pequeno" data-formulario href="/#contacto">Pedir información</a>
  </div>
  <nav class="menu-movil" aria-label="Secciones">
{enlaces}
  </nav>
</header>"""


PIE = f"""<section class="seccion seccion--gris" id="contacto">
  <div class="contenedor contacto">
    <h2>Pide información de los consultorios</h2>
    <p>Déjanos tus datos y un asesor te contacta por WhatsApp con la disponibilidad, los planos y las promociones vigentes.</p>
    <div class="botones centrar">
      <a class="boton" data-formulario href="/#contacto">Pedir información</a>
      <a class="boton boton--borde-oscuro" data-whatsapp href="/#contacto">Escribir por WhatsApp</a>
    </div>
    <p class="siguenos">Síguenos y entérate de los avances de la obra: {redes("redes redes--grande")}</p>
  </div>
</section>

<footer class="pie">
  <div class="contenedor pie__fila">
    <div>
      <img src="/assets/img/logo.png" alt="50 Doctors Hospital San Luis Potosí" width="160" height="45" class="pie__logo">
      <p>Hospital: {HOSPITAL["direccion"]}.<br>Oficina de ventas: {OFICINA["direccion"]}.</p>
      <p>{redes("redes redes--pie")}</p>
      <nav class="pie__menu" aria-label="Secciones">
        {" · ".join(f'<a href="{h}">{t}</a>' for h, t in MENU)}
      </nav>
    </div>
    <div class="pie__legal">
      <img src="/assets/img/inmobiliaria-autorizada.webp" alt="50 Doctors · Inmobiliaria autorizada" width="220" height="55" class="pie__sello" loading="lazy">
      <p>Comercializa <a href="https://www.blueinsights2011.com/" target="_blank" rel="noopener">Blue Insights 2011 SL</a>, empresa comercializadora y agencia de marketing de los hospitales 50&nbsp;Doctors en San Luis Potosí. La marca 50&nbsp;FIFTY&nbsp;DOCTORS® está registrada en el IMPI a nombre de su titular (registro n.º 2196212); sitio oficial: <a href="https://www.50doctors.mx" target="_blank" rel="noopener">50doctors.mx</a>.</p>
      <p>Imágenes representativas. Disponibilidad y condiciones sujetas a cambios sin previo aviso. <a href="https://fifty-doctors-crm-805505290896.us-central1.run.app/privacidad" target="_blank" rel="noopener">Aviso de privacidad</a>.</p>
    </div>
  </div>
</footer>

<a class="flotante" data-whatsapp href="/#contacto" aria-label="Escribir por WhatsApp">
  <svg viewBox="0 0 32 32" width="28" height="28" aria-hidden="true"><path fill="currentColor" d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3Zm0 23.6c-2 0-4-.6-5.7-1.6l-.4-.2-3.9 1 1-3.8-.3-.4A10.6 10.6 0 1 1 16 26.6Zm5.8-7.9c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7.1a8.7 8.7 0 0 1-4.3-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4s-1.2 1.1-1.2 2.8 1.2 3.3 1.4 3.5 2.4 3.7 5.9 5.2c2.2.9 3 1 4.1.8.7-.1 1.9-.8 2.2-1.5s.3-1.4.2-1.5-.3-.2-.6-.3Z"/></svg>
</a>
<script src="/assets/js/enlaces.js?v=11"></script>"""

LD_TORRE = {
    "@context": "https://schema.org",
    "@type": "Place",
    "name": "Torre médica 50 Doctors Hospital San Luis Potosí",
    "description": "Torre médica de 12 niveles con hospital propio, 192 consultorios médicos, 17 penthouses, 14 locales comerciales y 350 cajones de estacionamiento.",
    "url": DOMINIO + "/",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "Av. Paseo de los Horizontes 500",
        "addressLocality": "San Luis Potosí",
        "addressRegion": "S.L.P.",
        "addressCountry": "MX",
    },
}


def pagina(ruta: str, titulo: str, descripcion: str, cuerpo: str, ld: dict | None = None) -> str:
    url = DOMINIO + ruta
    ld_txt = (
        f'\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
        if ld else ""
    )
    return f"""<!doctype html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<!-- Google Ads, cuenta 209-593-1827 (CEO 2026-11-02). Las conversiones las
     manda enlaces.js al pulsar «Pedir información», «Concertar visita» o WhatsApp. -->
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18551963654"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'AW-18551963654');
</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#0039ea">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:site_name" content="50 Doctors SLP">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMINIO}/assets/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/img/icono-192.png?v=2">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png?v=2">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css?v=17">{ld_txt}
</head>
<body>
{cabecera(ruta)}
<main>
{cuerpo}
</main>
{_promo_flotante(ruta)}
{PIE}
</body>
</html>
"""


def titular(etiqueta: str, h1: str, sub: str, foto: str, alt: str, w: int, h: int) -> str:
    """La cabecera de foto de cada página interior."""
    return f"""<section class="portada portada--interior">
  <img class="portada__foto" src="/assets/img/{foto}" alt="{alt}" width="{w}" height="{h}" fetchpriority="high">
  <div class="portada__velo"></div>
  <div class="contenedor portada__texto">
    <p class="etiqueta">{etiqueta}</p>
    <h1>{h1}</h1>
    <p class="portada__sub">{sub}</p>
    <div class="botones">
      <a class="boton" data-formulario href="/#contacto">Pedir información</a>
      <a class="boton boton--claro" data-whatsapp href="/#contacto">WhatsApp</a>
    </div>
  </div>
</section>"""


CIFRAS = """<section class="cifras" aria-label="La torre en cifras">
  <div class="contenedor cifras__fila">
    <div><strong>192</strong><span>consultorios médicos</span></div>
    <div><strong>17</strong><span>penthouses</span></div>
    <div><strong>Hospital</strong><span>en el mismo edificio</span></div>
    <div><strong>24 h</strong><span>urgencias</span></div>
    <div><strong>12</strong><span>niveles</span></div>
    <div><strong>350</strong><span>cajones de estacionamiento</span></div>
    <div><strong>14</strong><span>locales comerciales</span></div>
  </div>
</section>"""


def tarjeta_enlace(href: str, titulo: str, texto: str, foto: str, alt: str) -> str:
    return f"""<a class="tarjeta tarjeta--enlace" href="{href}">
      <img src="/assets/img/{foto}" alt="{alt}" loading="lazy">
      <div>
        <h3>{titulo}</h3>
        <p>{texto}</p>
        <span class="tarjeta__mas">Ver más →</span>
      </div>
    </a>"""


# ── Promoción vigente (CEO 2026-11-06) ──────────────────────────────────
# «¡El mejor fin!»: destacada en Venta y promociones y con un anuncio flotante
# a la derecha en TODAS las demás páginas, que lleva a ella. Se apaga sola: al
# construir después de `hasta` no sale, y el navegador la quita a las 00:00 de
# México del día siguiente aunque nadie vuelva a construir. Para la próxima
# promo: cambiar este bloque (y la imagen) y volver a construir; PROMO = None
# la quita.
PAGINA_PROMOS = "/venta-y-promociones/"
PROMO: dict | None = {
    # Anterior: «¡El mejor fin!» 6–20 nov 2026 (15 % enganche/30 MSI o 0 %/24 MSI).
    "nombre": "Promo de cierre de año",
    "hasta": "2026-12-31",
    "vigencia": "Al apartar tu consultorio antes del 31 de diciembre de 2026",
    "texto": "¡Llega una oportunidad única para estrenar tu consultorio antes de que cierre el año! ¿Estabas esperando una señal para apartar tu consultorio? ¡Aquí la tienes!",
    "video": "promo-cierre-2026.mp4",        # 720×720, sale en lugar de la imagen
    "imagen": "promo-cierre-2026.webp",       # 720×720, póster del video
    "imagen_wh": (720, 720),
    "mini": "promo-cierre-2026-mini.webp",    # 360×360, la del flotante
    "mini_wh": (360, 360),
    "alt": "Promo de cierre de año 2026: 2 años de estacionamiento gratis en nuestro hospital 50 Doctors al apartar tu consultorio antes del 31 de diciembre.",
    "planes": [
        ("2 años", "de estacionamiento", "GRATIS en nuestro hospital 50 Doctors"),
    ],
    "corto": "estacionamiento gratis",   # el texto del flotante en el móvil
}


def _promo_vigente() -> bool:
    from datetime import date
    return bool(PROMO) and date.today().isoformat() <= PROMO["hasta"]


def _promo_fin_js() -> str:
    """Primer instante en que ya NO vale: 00:00 de México del día siguiente."""
    from datetime import date, timedelta
    sig = date.fromisoformat(PROMO["hasta"]) + timedelta(days=1)
    return f"{sig.isoformat()}T00:00:00-06:00"


def _promo_visual() -> str:
    w, h = PROMO.get("imagen_wh", (676, 868))
    if PROMO.get("video"):
        return (f'<video class="promo__img" src="/assets/video/{PROMO["video"]}" poster="/assets/img/{PROMO["imagen"]}" '
                f'width="{w}" height="{h}" autoplay muted loop playsinline controls preload="metadata" aria-label="{PROMO["alt"]}"></video>')
    return f'<img class="promo__img" src="/assets/img/{PROMO["imagen"]}" alt="{PROMO["alt"]}" width="{w}" height="{h}">'


def _promo_destacada() -> str:
    if not _promo_vigente():
        return ""
    planes = '\n        <p class="promo__o">o</p>\n'.join(
        f'        <div class="promo__plan"><strong>{p}</strong><span>{a}<b>{b}</b></span></div>'
        for p, a, b in PROMO["planes"]
    )
    return f"""
<section class="seccion promo" id="promocion" data-promo-hasta="{_promo_fin_js()}">
  <div class="contenedor promo__fila">
    {_promo_visual()}
    <div class="promo__texto">
      <p class="etiqueta">Promoción vigente</p>
      <h2>{PROMO['nombre']}</h2>
      {f'<p class="promo__intro">{PROMO["texto"]}</p>' if PROMO.get("texto") else ""}
      <div class="promo__planes">
{planes}
      </div>
      <p class="nota">{PROMO['vigencia']}. Términos y condiciones con tu asesor comercial 50 Doctors.</p>
      <div class="botones">
        <a class="boton" data-formulario href="/#contacto">Quiero la promoción</a>
        <a class="boton boton--borde-oscuro" data-whatsapp href="/#contacto">Preguntar por WhatsApp</a>
      </div>
    </div>
  </div>
</section>"""


def _promo_flotante(ruta: str) -> str:
    """Anuncio a la derecha en todas las páginas menos la de la promo."""
    if ruta == PAGINA_PROMOS or not _promo_vigente():
        return ""
    return f"""
<div class="promo-flotante" data-promo-hasta="{_promo_fin_js()}" hidden>
  <a href="{PAGINA_PROMOS}#promocion" aria-label="{PROMO['nombre']} {PROMO['vigencia'].lower()}: ver la promoción">
    <img class="promo-flotante__img" src="/assets/img/{PROMO['mini']}" alt="" width="{PROMO.get('mini_wh', (360, 462))[0]}" height="{PROMO.get('mini_wh', (360, 462))[1]}">
    <span class="promo-flotante__movil"><b>{PROMO['nombre']}</b> {PROMO["corto"]} →</span>
  </a>
  <button type="button" class="promo-flotante__cerrar" aria-label="Cerrar la promoción">×</button>
</div>"""


# ── Felicitación del día (CEO 2026-12-12) ──────────────────────────────
# Sale en la portada solo el día `dia`; el navegador la quita a las 00:00 de
# México del día siguiente (mismo `data-promo-hasta` que la promo).
FELICITACION: dict | None = {
    "dia": "2026-12-12",
    "imagen": "felicitacion-guadalupe-2026.webp",   # 818×818
    "titulo": "Feliz día de la Virgen de Guadalupe",
    "texto": "Este 12 de diciembre, el equipo de 50 Doctors en San Luis Potosí les desea un feliz día a todos los médicos y a sus familias.",
    "alt": "12 de diciembre, Feliz día de la Virgen de Guadalupe. El equipo de 50 Doctors en San Luis Potosí.",
}


def _felicitacion() -> str:
    from datetime import date, timedelta
    if not FELICITACION or date.today().isoformat() > FELICITACION["dia"]:
        return ""
    fin = (date.fromisoformat(FELICITACION["dia"]) + timedelta(days=1)).isoformat() + "T00:00:00-06:00"
    return f"""
<section class="seccion felicitacion" data-promo-hasta="{fin}">
  <div class="contenedor felicitacion__fila">
    <img class="felicitacion__img" src="/assets/img/{FELICITACION['imagen']}" alt="{FELICITACION['alt']}" width="818" height="818">
    <div>
      <p class="etiqueta">12 de diciembre</p>
      <h2>{FELICITACION['titulo']}</h2>
      <p>{FELICITACION['texto']}</p>
    </div>
  </div>
</section>"""


# Direcciones viejas que Google ya conoce: una página mínima que manda a la
# nueva (GitHub Pages no hace redirecciones de servidor).
REDIRECCIONES = {"/preventa/": PAGINA_PROMOS}


def _redireccion(destino: str) -> str:
    url = DOMINIO + destino
    return f"""<!doctype html>
<html lang="es-MX"><head><meta charset="utf-8">
<title>Venta y promociones · 50 Doctors SLP</title>
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={destino}">
<script>location.replace("{destino}" + location.hash);</script>
</head><body><p>Esta página se ha movido a <a href="{destino}">Venta y promociones</a>.</p></body></html>
"""


# ── Páginas ──────────────────────────────────────────────────────────────

PAGINAS: dict[str, tuple[str, str, str, dict | None]] = {}

PAGINAS["/"] = (
    "Consultorios en venta en San Luis Potosí · Torre médica con hospital · 50 Doctors SLP",
    "Consultorios en venta en San Luis Potosí, en una torre médica con hospital propio: quirófanos, urgencias 24 h, terapia intensiva e imagenología. Av. Paseo de los Horizontes 500. Venta y promociones.",
    f"""<section class="portada">
  <img class="portada__foto" src="/assets/img/torre-slp.webp" alt="Render de la torre médica 50 Doctors Hospital en San Luis Potosí" width="1600" height="1313" fetchpriority="high">
  <div class="portada__velo"></div>
  <div class="contenedor portada__texto">
    <p class="etiqueta">Venta y promociones · San Luis Potosí</p>
    <h1>Consultorios en venta en San Luis Potosí: torre médica con hospital propio</h1>
    <p class="portada__sub">Quirófanos, urgencias 24 h y terapia intensiva en tu mismo edificio. {DIRECCION}. La obra ya está en marcha: es el momento de elegir tu ubicación.</p>
    <div class="botones">
      <a class="boton" data-formulario href="/#contacto">Pedir información</a>
      <a class="boton boton--claro" data-whatsapp href="/#contacto">Escribir por WhatsApp</a>
    </div>
  </div>
</section>
{_felicitacion()}
{CIFRAS}
<section class="seccion">
  <div class="contenedor">
    <p class="etiqueta centrado">Conoce el proyecto</p>
    <h2 class="centrado">Todo lo que necesita tu consulta, en un solo edificio</h2>
    <div class="tarjetas tarjetas--enlace">
    {tarjeta_enlace("/consultorios/", "Los consultorios", "De 22 a 32 m², sin divisiones para adaptarlos a tu especialidad.", "consultorio.webp", "Consultorio médico")}
    {tarjeta_enlace("/hospital/", "El hospital", "Quirófanos, urgencias 24 h, UCI, laboratorio e imagenología en la misma torre.", "quirofano.webp", "Quirófano 50 Doctors")}
    {tarjeta_enlace("/ubicacion/", "La ubicación", "Av. Paseo de los Horizontes 500, zona Horizontes, con 350 cajones.", "torre-slp.webp", "Torre 50 Doctors SLP")}
    {tarjeta_enlace("/venta-y-promociones/", "Venta y promociones", "Las promociones vigentes y cómo apartar tu consultorio.", "obra-2026-12-09-1.webp", "Vista aérea de la excavación en la obra del hospital 50 Doctors SLP")}
    </div>
  </div>
</section>
<section class="seccion seccion--gris">
  <div class="contenedor">
    <p class="etiqueta centrado">Por qué un consultorio propio</p>
    <h2 class="centrado">Deja de pagar renta y construye patrimonio</h2>
    <div class="tarjetas">
      <article class="tarjeta"><h3>Pacientes del propio hospital</h3><p>Un hospital en el edificio trae flujo de pacientes, estudios e interconsultas a la puerta de tu consultorio.</p></article>
      <article class="tarjeta"><h3>Un activo que es tuyo</h3><p>Lo que hoy pagas de renta se convierte en patrimonio: un inmueble especializado en una zona de crecimiento.</p></article>
      <article class="tarjeta"><h3>También como inversión</h3><p>Los médicos son inquilinos estables y de largo plazo. Puedes usarlo tú o rentarlo a otro especialista.</p></article>
    </div>
  </div>
</section>""",
    {**LD_TORRE, "@context": "https://schema.org"},
)

PAGINAS["/hospital/"] = (
    "Consultorio junto a hospital en San Luis Potosí · Quirófanos y urgencias 24 h · 50 Doctors",
    "Consultorios en una torre con hospital 50 Doctors en San Luis Potosí: 3 quirófanos, 30 habitaciones, terapia intensiva, urgencias 24 h, hemodinamia, laboratorio e imagenología.",
    titular("El hospital", "Tu consulta, junto a un hospital completo",
            "Tus pacientes se operan, se estudian y se atienden de urgencia sin salir del edificio. Tú pasas de la consulta al quirófano en un elevador.",
            "quirofano.webp", "Quirófano de un hospital 50 Doctors", 1600, 1158)
    + """
<section class="seccion">
  <div class="contenedor dos-col">
    <div>
      <h2>Lo que tiene el hospital</h2>
      <p>La torre incluye un hospital 50 Doctors en sus primeros niveles, pensado para dar servicio a los médicos del edificio y a sus pacientes.</p>
      <ul class="lista">
        <li>3 quirófanos</li>
        <li>30 habitaciones</li>
        <li>Terapia intensiva (UCI)</li>
        <li>Urgencias 24 horas y sala de choque</li>
        <li>Sala de hemodinamia</li>
        <li>Laboratorio e imagenología</li>
      </ul>
    </div>
    <div class="galeria-2">
      <img src="/assets/img/hospital-pasillo.webp" alt="Pasillo de hospital 50 Doctors" width="1600" height="1067" loading="lazy">
      <img src="/assets/img/quirofano.webp" alt="Quirófano 50 Doctors" width="1600" height="1158" loading="lazy">
    </div>
  </div>
</section>
<section class="seccion seccion--gris">
  <div class="contenedor">
    <h2 class="centrado">Qué significa para tu práctica</h2>
    <div class="tarjetas">
      <article class="tarjeta"><h3>Cirugía sin trasladarte</h3><p>Operas en el mismo edificio donde pasas consulta: menos tiempo perdido y más control sobre tus pacientes.</p></article>
      <article class="tarjeta"><h3>Estudios al momento</h3><p>Laboratorio e imagenología a un piso de distancia: tus pacientes resuelven todo en una visita.</p></article>
      <article class="tarjeta"><h3>Respaldo 24 horas</h3><p>Urgencias y terapia intensiva disponibles día y noche, para ti y para tus pacientes.</p></article>
    </div>
  </div>
</section>""",
    None,
)

PAGINAS["/consultorios/"] = (
    "Consultorios de 22 a 32 m² en venta en San Luis Potosí · 50 Doctors SLP",
    "Consultorios médicos de 22 a 32 m² en San Luis Potosí, entregados sin divisiones para adaptarlos a tu especialidad. Acabados de calidad, seguridad 24/7, elevadores y estacionamiento.",
    titular("Los consultorios", "Un consultorio propio, a la medida de tu especialidad",
            "De 22 a 32 m² en los niveles 4 a 11, entregados sin divisiones para que los distribuyas como necesites.",
            "consultorio-real.webp", "Consultorio médico 50 Doctors", 1200, 1600)
    + """
<section class="seccion">
  <div class="contenedor dos-col">
    <div>
      <h2>Acabados de calidad</h2>
      <ul class="lista lista--2col">
        <li>Piso de porcelanato</li>
        <li>Puerta principal de cristal templado</li>
        <li>Iluminación LED en plafones</li>
        <li>Tablaroca con aislante acústico y térmico</li>
        <li>Instalación eléctrica, hidráulica y sanitaria</li>
        <li>Acometida de telefonía</li>
        <li>Ventanas y cancelería de aluminio</li>
        <li>Pintura vinílica en muros y plafones</li>
      </ul>
      <p class="nota">Los consultorios se entregan sin divisiones ni mobiliario. Te proponemos varias distribuciones según tu especialidad.</p>
    </div>
    <div class="galeria-mosaico">
      <img src="/assets/img/maqueta.webp" alt="Maqueta de la torre 50 Doctors SLP en la oficina de ventas" width="478" height="850" loading="lazy">
      <img src="/assets/img/consultorio.webp" alt="Consultorio amueblado, ejemplo de distribución" width="914" height="1600" loading="lazy">
      <img src="/assets/img/pasillo-consultorios.webp" alt="Pasillo de consultorios" width="1082" height="1600" loading="lazy">
    </div>
  </div>
</section>
<section class="seccion seccion--gris">
  <div class="contenedor">
    <h2 class="centrado">Servicios de la torre</h2>
    <ul class="lista lista--3col">
      <li>Seguridad privada 24/7</li>
      <li>Sistema de videovigilancia</li>
      <li>Elevadores</li>
      <li>Estacionamiento para pacientes</li>
      <li>Mantenimiento de áreas comunes</li>
      <li>Limpieza de áreas comunes</li>
      <li>Seguro de la torre</li>
      <li>Administrador del edificio</li>
      <li>Sistema contra incendios</li>
      <li>Área comercial</li>
    </ul>
  </div>
</section>""",
    None,
)

PAGINAS["/ubicacion/"] = (
    "Ubicación del hospital y oficina de ventas · Consultorios 50 Doctors San Luis Potosí",
    "El hospital 50 Doctors se construye en Av. Paseo de los Horizontes 500 (Lomas del Lago), San Luis Potosí. La oficina de ventas está en Paseo de los Horizontes 418.",
    titular("Ubicación", "Dónde está el hospital y dónde te atendemos",
            "Son dos puntos de la misma avenida: el terreno donde se construye el hospital y, un poco antes, nuestra oficina de ventas.",
            "torre-slp.webp", "Torre 50 Doctors en Av. Paseo de los Horizontes", 1600, 1313)
    + f"""
<section class="seccion">
  <div class="contenedor">
    <p class="centrado estrecho">El hospital y la oficina están en la <strong>misma avenida</strong>: la oficina queda antes y el terreno del hospital, más adelante.</p>
    <p class="centrado"><a class="boton boton--borde-oscuro" href="{_ruta()}" target="_blank" rel="noopener">Ver el camino de la oficina al hospital</a></p>
    <div class="lugares">
      <article class="lugar lugar--hospital">
        <div class="mapa"><iframe title="Mapa del hospital 50 Doctors" src="{_embed(HOSPITAL)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
        <p class="etiqueta">🏥 Aquí se construye el hospital</p>
        <h2>{HOSPITAL["nombre"]}</h2>
        <p>{HOSPITAL["direccion"]}.</p>
        <p class="nota">Es el terreno de la torre: todavía no hay oficina en la obra.</p>
        <a class="boton boton--borde-oscuro" href="{_maps(HOSPITAL)}" target="_blank" rel="noopener">Cómo llegar al terreno</a>
      </article>
      <article class="lugar lugar--oficina">
        <div class="mapa"><iframe title="Mapa de la oficina de ventas" src="{_embed(OFICINA)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
        <p class="etiqueta">📍 Aquí te atendemos</p>
        <h2>{OFICINA["nombre"]}</h2>
        <p>{OFICINA["direccion"]}.</p>
        <p class="nota">Te enseñamos planos, disponibilidad y condiciones. Pide información y te contactamos.</p>
        <div class="botones">
          <a class="boton" data-formulario href="/#contacto">Pedir información</a>
          <a class="boton boton--borde-oscuro" href="{_maps(OFICINA)}" target="_blank" rel="noopener">Cómo llegar a la oficina</a>
        </div>
      </article>
    </div>
  </div>
</section>""",
    LD_TORRE,
)

PAGINAS[PAGINA_PROMOS] = (
    "Venta de consultorios médicos y promociones en San Luis Potosí · 50 Doctors SLP",
    "Consultorios médicos en venta en la torre 50 Doctors de San Luis Potosí, con promociones de enganche y meses sin intereses. Elige la mejor ubicación y aparta con facilidades de pago.",
    titular("Venta y promociones", "Tu consultorio, a tu alcance",
            "La obra ya está en marcha: comprar ahora te permite elegir la mejor ubicación dentro de la torre y aprovechar las promociones vigentes.",
            "torre-slp.webp", "Torre 50 Doctors SLP", 1600, 1313)
    + _promo_destacada()
    + """
<section class="seccion">
  <div class="contenedor">
    <h2 class="centrado">Por qué comprar ahora</h2>
    <div class="tarjetas">
      <article class="tarjeta"><h3>Eliges ubicación</h3><p>Al principio hay más consultorios donde elegir: piso, orientación, vistas y cercanía a elevadores.</p></article>
      <article class="tarjeta"><h3>Apartas y congelas</h3><p>Al apartar se respetan la ubicación y las condiciones que pactas con tu asesor.</p></article>
      <article class="tarjeta"><h3>Facilidades de pago</h3><p>Planes de pago durante la obra. Tu asesor te explica las opciones disponibles.</p></article>
    </div>
  </div>
</section>
<section class="seccion seccion--gris">
  <div class="contenedor">
    <h2 class="centrado">Estado de la obra</h2>
    <p class="centrado estrecho">La obra vista con dron en diciembre de 2026: la excavación del terreno avanza junto a Av. Paseo de los Horizontes.</p>
    <figure class="obra-video obra-video--ancho">
      <video src="/assets/video/obra-2026-12-09-dron.mp4" poster="/assets/img/obra-2026-12-09-dron.webp" width="1024" height="576" autoplay muted loop playsinline controls preload="metadata" aria-label="Video con dron de la excavación en la obra del hospital 50 Doctors SLP"></video>
      <figcaption>Vista con dron de la obra · dic 2026</figcaption>
    </figure>
    <div class="obra obra--dos">
      <figure><img src="/assets/img/obra-2026-12-09-1.webp" alt="Vista aérea cenital de la excavación con buldócer y cargador en la obra" width="1200" height="675" loading="lazy"><figcaption>La excavación desde arriba · dic 2026</figcaption></figure>
      <figure><img src="/assets/img/obra-2026-12-09-2.webp" alt="Vista aérea de la obra junto al puente de Av. Paseo de los Horizontes" width="1200" height="675" loading="lazy"><figcaption>La obra junto a la avenida · dic 2026</figcaption></figure>
    </div>
    <h3 class="centrado obra-historico">Avances anteriores</h3>
    <p class="centrado estrecho"><strong>7 de diciembre de 2026.</strong> Sigue el movimiento de tierras y el terreno ya está cercado.</p>
    <div class="obra-videos">
      <figure class="obra-video">
        <video src="/assets/video/obra-2026-12-07-2.mp4" poster="/assets/img/obra-2026-12-07-2.webp" width="478" height="850" muted loop playsinline controls preload="metadata" aria-label="Video del buldócer moviendo tierra en la obra del hospital"></video>
        <figcaption>Movimiento de tierras · 7 dic 2026</figcaption>
      </figure>
      <figure class="obra-video">
        <video src="/assets/video/obra-2026-12-07-3.mp4" poster="/assets/img/obra-2026-12-07-3.webp" width="478" height="850" muted loop playsinline controls preload="metadata" aria-label="Video del terreno removido junto a Av. Paseo de los Horizontes"></video>
        <figcaption>Terreno removido junto a la avenida · 7 dic 2026</figcaption>
      </figure>
      <figure class="obra-video">
        <video src="/assets/video/obra-2026-12-07-1.mp4" poster="/assets/img/obra-2026-12-07-1.webp" width="478" height="850" muted loop playsinline controls preload="metadata" aria-label="Video del terreno cercado con la lona del hospital 50 Doctors"></video>
        <figcaption>Terreno cercado con la lona del hospital · 7 dic 2026</figcaption>
      </figure>
    </div>
    <p class="centrado estrecho obra-historico__fecha"><strong>17 de noviembre de 2026.</strong> Llegan las máquinas y empieza el movimiento de tierras.</p>
    <figure class="obra-video">
      <video src="/assets/video/terreno-hoy.mp4" poster="/assets/img/terreno-hoy.webp" width="478" height="850" muted loop playsinline controls preload="metadata" aria-label="Video de las máquinas trabajando en el terreno del hospital el 17 de noviembre"></video>
      <figcaption>Movimiento de tierras en el terreno · 17 nov 2026</figcaption>
    </figure>
    <p class="centrado estrecho obra-historico__fecha"><strong>Octubre de 2026.</strong> La valla ya está puesta y se hacen los estudios del suelo.</p>
    <div class="obra">
      <figure><img src="/assets/img/valla-obra.webp" alt="Valla de obra «Venta de consultorios» en el terreno" width="848" height="480" loading="lazy"><figcaption>La valla de obra, en la avenida · oct 2026</figcaption></figure>
      <figure><img src="/assets/img/estudio-suelo.webp" alt="Perforadora haciendo el estudio del suelo en el terreno" width="848" height="480" loading="lazy"><figcaption>Estudios del suelo, antes de arrancar la obra · oct 2026</figcaption></figure>
      <figure><img src="/assets/img/terreno-aereo.webp" alt="Vista aérea del terreno del hospital y la avenida" width="848" height="480" loading="lazy"><figcaption>El terreno desde el aire · oct 2026</figcaption></figure>
    </div>
  </div>
</section>
<section class="seccion">
  <div class="contenedor estrecho">
    <h2 class="centrado">Cómo apartar tu consultorio</h2>
    <ol class="pasos">
      <li><strong>Pide información.</strong> Te enviamos disponibilidad, planos y condiciones.</li>
      <li><strong>Elige tu consultorio.</strong> Te ayudamos a escoger el que mejor encaja con tu especialidad.</li>
      <li><strong>Aparta.</strong> Firmas con tu asesor y tu consultorio queda reservado.</li>
    </ol>
  </div>
</section>""",
    None,
)

PAGINAS["/red-50-doctors/"] = (
    "50 Doctors: red de hospitales y torres médicas en México · Consultorios en San Luis Potosí",
    "50 Doctors tiene más de 2,000 consultorios construidos y hospitales en operación en Puebla, La Paz, Villahermosa, Tampico, León, Boca del Río, Metepec, Torreón, Oaxaca y la CDMX.",
    titular("La red 50 Doctors", "Miles de médicos ya confían en 50 Doctors",
            "Más de 2,000 consultorios construidos y hospitales en operación en todo México. San Luis Potosí es el siguiente.",
            "red-puebla.webp", "Torres Médicas 50 Doctors en operación", 929, 1238)
    + """
<section class="seccion">
  <div class="contenedor">
    <h2 class="centrado">Hospitales y torres médicas en operación</h2>
    <p class="centrado estrecho">Puebla, La Paz, Villahermosa, Tampico, León, Boca del Río, Metepec, Torreón, Oaxaca y la Ciudad de México, con nuevos hospitales en desarrollo en todo el país.</p>
    <div class="red">
      <img src="/assets/img/red-puebla.webp" alt="Torres Médicas 50 Doctors" loading="lazy">
      <img src="/assets/img/red-torre-2.webp" alt="Torre médica 50 Doctors" loading="lazy">
      <img src="/assets/img/red-torre-3.webp" alt="Hospital 50 Doctors" loading="lazy">
      <img src="/assets/img/red-torre-4.webp" alt="Torre médica 50 Doctors" loading="lazy">
    </div>
    <p class="centrado nota">Más información de la red en el sitio oficial: <a href="https://www.50doctors.mx" target="_blank" rel="noopener">50doctors.mx</a>.</p>
  </div>
</section>""",
    None,
)


def _noticias() -> str:
    """Tarjetas de lo publicado en Instagram (noticias.json).

    Las saca del CRM (`meta_publicaciones`) un script aparte: texto sin
    hashtags ni teléfonos y la miniatura guardada aquí, porque la de Instagram
    caduca. Sin precios: se revisó al sacarlas."""
    import html
    from datetime import date
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
             "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    items = json.loads((RAIZ / "noticias.json").read_text(encoding="utf-8"))
    tarjetas = []
    for n in items:
        d = date.fromisoformat(n["fecha"])
        titulo, texto = n["titulo"], n["texto"]
        # «¡Atención, doctores…!» encabeza casi todas: como titular no dice
        # nada, así que se usa la primera frase del texto.
        if titulo.lower().startswith("¡atención") and texto:
            import re
            partes = re.split(r"(?<=[.!?…])\s+", texto, maxsplit=1)
            titulo, texto = partes[0], (partes[1] if len(partes) > 1 else "")
        tarjetas.append(f"""<article class="noticia">
      <a href="{n['enlace']}" target="_blank" rel="noopener" class="noticia__foto">
        <img src="{n['imagen']}" alt="" loading="lazy">
      </a>
      <div class="noticia__texto">
        <p class="noticia__fecha">{d.day} de {meses[d.month - 1]} de {d.year}</p>
        <h3>{html.escape(titulo)}</h3>
        <p>{html.escape(texto)}</p>
        <a class="enlace" href="{n['enlace']}" target="_blank" rel="noopener">Ver en {'Facebook' if n.get('red') == 'facebook' else 'Instagram'} →</a>
      </div>
    </article>""")
    return "\n    ".join(tarjetas)


# Lo que han contado otros de la primera piedra (12-nov-2026): prensa y
# cuentas oficiales. A mano, no lo trae el script de noticias. Titulares de
# Líder Empresarial, CMIC y DIF sacados de la dirección (no se dejan leer).
PRENSA = [
    ("Líder Empresarial", "50 Doctors coloca la primera piedra en SLP: 192 consultorios",
     "https://www.liderempresarial.com/50-doctors-coloca-primera-piedra-en-slp-192-consultorios-y-620-mdp-de-inversion/"),
    ("Antena San Luis", "Galindo coloca primera piedra del hospital Fifty Doctors; destaca inversión privada en salud",
     "https://antenasanluis.mx/galindo-primera-piedra-fifty-doctors/"),
    ("El Momento", "Destaca Galindo inversión privada para fortalecer servicios de salud en SLP",
     "https://periodicoelmomento.com/destaca-galindo-inversion-privada-para-fortalecer-servicios-de-salud-en-slp/"),
    ("Desarrollo Económico SLP", "El Ayuntamiento, con el alcalde Enrique Galindo, en la primera piedra del hospital",
     "https://www.facebook.com/DesarrolloEcoSL/posts/hoy-liderados-por-nuestro-alcalde-enrique-galindo-asistimos-a-la-colocaci%C3%B3n-de-l/1788655622786742/"),
    ("CMIC San Luis Potosí", "La Cámara de la Construcción acompaña al alcalde en la colocación de la primera piedra",
     "https://www.facebook.com/CMICSanLuis/posts/la-cmic-san-luis-potos%C3%AD-acompa%C3%B1%C3%B3-al-alcalde-enrique-galindo-ceballos-en-la-coloc/1531841098964823/"),
    ("DIF Municipal SLP", "El DIF Municipal, en el arranque del hospital 50 Doctors",
     "https://x.com/DIFMunicipalSLP/status/2121006784215499246"),
    ("50 Doctors", "San Luis Potosí se suma a un nuevo capítulo en la historia de 50 Doctors",
     "https://www.facebook.com/fiftydoctors/posts/%EF%B8%8F-san-luis-potos%C3%AD-se-suma-a-un-nuevo-cap%C3%ADtulo-en-la-historia-de-50-doctors-la-co/122212888550750331/"),
]


def _prensa() -> str:
    import html
    return "\n      ".join(
        f"""<li><a href="{url}" target="_blank" rel="noopener"><span class="prensa__medio">{html.escape(medio)}</span>
        <span class="prensa__titular">{html.escape(titular_)}</span></a></li>"""
        for medio, titular_, url in PRENSA)


PAGINAS["/noticias/"] = (
    "Noticias del hospital 50 Doctors San Luis Potosí · Avances y novedades",
    "Novedades del nuevo hospital 50 Doctors en San Luis Potosí: avances del proyecto, los consultorios en venta y las promociones.",
    titular("Noticias", "Lo último del hospital 50 Doctors San Luis Potosí",
            "Avances del proyecto, los consultorios y las promociones, tal como los contamos en nuestras redes.",
            "torre-slp.webp", "Torre 50 Doctors SLP", 1600, 1313)
    + f"""
<section class="seccion seccion--gris" id="en-los-medios">
  <div class="contenedor">
    <p class="etiqueta">En los medios</p>
    <h2>La primera piedra, contada por otros</h2>
    <p>El 12 de noviembre de 2026 colocamos la primera piedra del hospital en Paseo de los Horizontes 500, con el alcalde Enrique Galindo. Esto es lo que publicaron la prensa y las instituciones que nos acompañaron.</p>
    <ul class="prensa">
      {_prensa()}
    </ul>
  </div>
</section>
<section class="seccion">
  <div class="contenedor">
    <p class="etiqueta">En nuestras redes</p>
    <div class="noticias">
    {_noticias()}
    </div>
    <p class="centrado siguenos">Todas las novedades, en nuestras redes: {redes("redes redes--grande")}</p>
  </div>
</section>""",
    None,
)


# ── Preguntas frecuentes (CEO 2026-10-12: «monta una hoja al final de
#    preguntas frecuentes»). Respuestas cortas y concretas: es lo que citan
#    Google, ChatGPT y Gemini al contestar. Sin precios, como toda la web.
PREGUNTAS = [
    ("¿Dónde está la torre 50 Doctors de San Luis Potosí?",
     "El hospital se construye en Av. Paseo de los Horizontes 500, Fraccionamiento Lomas del Lago, "
     "San Luis Potosí. La oficina de ventas está en Paseo de los Horizontes 418, planta baja del "
     "edificio Habi, en la misma avenida."),
    ("¿Qué tiene el hospital del edificio?",
     "Tres quirófanos, 30 habitaciones, terapia intensiva (UCI), urgencias 24 horas con sala de "
     "choque, sala de hemodinamia, laboratorio e imagenología, todo en los primeros niveles de la torre."),
    ("¿Cuántos consultorios hay y de qué tamaño son?",
     "La torre tiene 192 consultorios médicos, de 22 a 32 m², en los niveles 4 a 11, y 17 penthouses. "
     "En planta baja hay 14 locales comerciales."),
    ("¿Cómo se entregan los consultorios?",
     "Sin divisiones ni mobiliario, para que los distribuyas según tu especialidad, con piso de "
     "porcelanato, puerta de cristal templado, iluminación LED, tablaroca con aislante acústico y "
     "térmico e instalaciones eléctrica, hidráulica, sanitaria y de telefonía."),
    ("¿Hay estacionamiento para pacientes?",
     "Sí: la torre tiene 350 cajones de estacionamiento."),
    ("¿Qué servicios incluye la torre?",
     "Seguridad privada 24/7 y videovigilancia, elevadores, mantenimiento y limpieza de áreas "
     "comunes, seguro de la torre, administrador del edificio y sistema contra incendios."),
    ("¿Para qué especialidades sirven?",
     "Para cualquier especialidad médica, incluida la odontología. Como se entregan sin divisiones, "
     "te proponemos distribuciones según lo que necesite tu consulta."),
    ("¿En qué fase está el proyecto?",
     "Los consultorios ya están a la venta y la obra está en marcha. Comprar ahora permite "
     "elegir la mejor ubicación dentro de la torre. Tu asesor te da el calendario de obra y de entrega."),
    ("¿Cómo aparto mi consultorio?",
     "Pides información, eliges con tu asesor el consultorio que encaja con tu especialidad y lo "
     "apartas: quedan reservados la ubicación y las condiciones que pactes."),
    ("¿Hay facilidades de pago?",
     "Sí, hay planes de pago durante la obra. Tu asesor te explica las opciones disponibles en cada momento."),
    ("¿Hay promociones?",
     "Sí, hay promociones por temporada, con enganche reducido y meses sin intereses. Las vigentes "
     "están en la página «Venta y promociones»; los términos y condiciones, con tu asesor comercial."),
    ("¿Puedo comprar un consultorio como inversión?",
     "Sí. Puedes usarlo tú o rentarlo a otro especialista: los médicos son inquilinos estables y de "
     "largo plazo, y el hospital del edificio atrae pacientes."),
    ("¿Puedo visitar la oficina de ventas?",
     "Sí, en Paseo de los Horizontes 418, planta baja. Pide información y te contactamos para atenderte."),
    ("¿Quién comercializa los consultorios?",
     "Blue Insights 2011 SL, empresa comercializadora y agencia de marketing de los hospitales "
     "50 Doctors en San Luis Potosí. La marca 50 FIFTY DOCTORS® es de su titular; el sitio oficial "
     "de la red es 50doctors.mx."),
]


def _faq_html() -> str:
    import html
    return "\n".join(
        f"""      <details class="faq">
        <summary>{html.escape(p)}</summary>
        <p>{html.escape(r)}</p>
      </details>"""
        for p, r in PREGUNTAS
    )


LD_FAQ = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
        {"@type": "Question", "name": p, "acceptedAnswer": {"@type": "Answer", "text": r}}
        for p, r in PREGUNTAS
    ],
}

PAGINAS["/preguntas-frecuentes/"] = (
    "Preguntas frecuentes · Consultorios médicos en venta en San Luis Potosí · 50 Doctors SLP",
    "Dónde está la torre, qué tiene el hospital, tamaños de los consultorios, estacionamiento, "
    "servicios, promociones y cómo apartar: las respuestas sobre los consultorios 50 Doctors en San Luis Potosí.",
    titular("Preguntas frecuentes", "Todo lo que nos preguntan los médicos",
            "Ubicación, hospital, consultorios, promociones y cómo apartar, en respuestas cortas.",
            "torre-slp.webp", "Torre 50 Doctors SLP", 1600, 1313)
    + f"""
<section class="seccion">
  <div class="contenedor estrecho">
{_faq_html()}
    <p class="centrado nota">¿No está tu pregunta? Pide información o escríbenos por WhatsApp y te respondemos.</p>
  </div>
</section>""",
    LD_FAQ,
)


def construir() -> None:
    for ruta, (titulo, desc, cuerpo, ld) in PAGINAS.items():
        destino = RAIZ / ruta.strip("/") / "index.html" if ruta != "/" else RAIZ / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina(ruta, titulo, desc, cuerpo, ld), encoding="utf-8")
        print("ok", ruta)
    for vieja, nueva in REDIRECCIONES.items():
        destino = RAIZ / vieja.strip("/") / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(_redireccion(nueva), encoding="utf-8")
        print("ok", vieja, "->", nueva)
    # Noticias cambia sola (actualizar_noticias.py): su fecha es la de la
    # última noticia, para que Google vuelva a pasar cuando hay algo nuevo.
    ultima = max(
        [n["fecha"] for n in json.loads((RAIZ / "noticias.json").read_text(encoding="utf-8"))]
        + [HOY]
    )
    urls = "\n".join(
        f"  <url><loc>{DOMINIO}{r}</loc><lastmod>{ultima if r == '/noticias/' else HOY}</lastmod>"
        f"<priority>{'1.0' if r == '/' else '0.8'}</priority></url>"
        for r in PAGINAS
    )
    (RAIZ / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
        encoding="utf-8",
    )
    print("ok sitemap.xml")


if __name__ == "__main__":
    construir()
