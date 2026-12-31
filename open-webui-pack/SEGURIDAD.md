# Evitar filtraciones de código en Open WebUI

Capas, de la más fuerte a la más débil. La única garantía total es la
primera: lo que no tiene red, no filtra.

## 1. Separación por modelo (ya aplicada en el pack)

- **Programador, Revisor y Arquitecto no tienen herramientas de internet**
  enlazadas ni búsqueda web activada: trabajan solo con lo que les pegas y
  con el conocimiento local. Pega el código ahí.
- **Investigador y Web Access sí salen**, pero no les pegues código del
  proyecto: son para buscar fuera, no para trabajar dentro.
- Firecrawl, si lo conectas, enlázalo solo al Investigador: sus consultas
  y URL salen hacia Firecrawl Cloud.

## 2. Guardia anti-filtración en las herramientas (v11)

`busqueda_web` y `github_publico` bloquean consultas que parezcan código
pegado, bloques con ```, texto largo, secretos (claves `sk-`, tokens de
GitHub, claves privadas, `password=`...) o rutas internas. La skill
`anti-filtraciones` instruye al modelo a buscar en términos genéricos.

## 3. Ajustes de la instancia

- **Settings > Features > Community Sharing: apagado** (viene encendido):
  elimina el botón de compartir chats en openwebui.com.
- No compartas chats con código mediante enlaces de compartir.
- `OFFLINE_MODE=true` en el entorno apaga las llamadas propias de Open
  WebUI (chequeo de versión, descargas de Hugging Face). No bloquea la
  búsqueda web ni las herramientas: eso sigue saliendo si lo usas.
- No instales herramientas ni funciones de la comunidad sin leer el
  código: ejecutan Python arbitrario en tu servidor y podrían exfiltrar.
- La API key de guardado en conocimiento actúa como tú: no la subas a
  ningún repo ni la pegues en chats.

## 4. Red (la garantía de verdad)

Si un proyecto es realmente sensible, la opción fuerte es que el
contenedor de Open WebUI no tenga salida a internet salvo a Ollama, y
usar el Investigador en otra instancia o asumir que sin red no busca.
Un cortafuegos de salida en el Ubuntu (UFW/iptables por contenedor)
consigue lo mismo sin tocar Open WebUI.
