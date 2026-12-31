# Pack Open WebUI para Gothan (v11, para Open WebUI 0.14.2)

Herramientas, skills, modelos, conocimiento y prompts para tu servidor,
con tu setup actual (weui.zip) podado e integrado: ver `MIGRACION.md`.
Sin plugins de la comunidad: todo el código es tuyo y auditable.
Pensado para uso personal, programación y uso general, con tu búsqueda
web de DuckDuckGo ya configurada.

## Qué trae

- `skills/` — 11 skills en Markdown (6 de método + tus 5 de frontend React/TS).
- `herramientas/` — 4 herramientas Python para Workspace > Tools, con JSON
  importables en `herramientas/importables/` para busqueda_web y github_publico.
- `modelos/importables/modelos-gothan.json` — 7 modelos importables de una
  vez (los 6 de las fichas + tu Web Access) con bases exactas de tu
  selector. `modelos/MODELOS.md` queda como referencia y pruebas rápidas.
- `conocimiento/` — 4 bases de conocimiento general sobre IA local (una
  carpeta por base): mundo IA, Ollama y modelos locales, Docker y
  Ubuntu, y Open WebUI.
- `prompts/prompts-gothan.json` — 13 prompts con comando `/` y formulario
  de variables, listos para importar de una vez.
- `mcp/FIRECRAWL.md` — Firecrawl gratis y sin API key: ruta keyless
  alojada en 2 minutos o autoalojada sin nube, con su letra pequeña.

## Orden de instalación

### 1. Skills (1 minuto)

En **Workspace > Skills**, abre el menú junto a **Create** y elige
**Import**. Sube `skills-gothan.zip` (va dentro del zip principal, junto
a este README). En la vista previa elige **Create** para las nuevas y
**Skip** para tus 5 de frontend si ya las tienes.

### 2. Herramientas (3 minutos)

Por cada archivo de `herramientas/`:

1. **Workspace > Tools > + > Create**.
2. Pega el contenido completo del `.py`. El editor rellena nombre y
   descripción desde la cabecera del archivo.
3. Guarda. Repite con las cuatro.

La herramienta **Estado de Ollama** tiene una Valve con la URL de Ollama.
El valor por defecto es `http://host.docker.internal:11434` (Open WebUI
en Docker, Ollama en el host). Si tu Ollama corre en otro contenedor de
la misma red Docker, cambia la Valve a `http://<contenedor-ollama>:11434`.
Si Open WebUI no corre en Docker, usa `http://localhost:11434`.

### 3. Modelos (10 minutos)

En **Workspace > Models**, menú junto a **+** > **Import**, sube
`modelos/importables/modelos-gothan.json`. Revisa en uno que **Function
Calling = Native** y que skills y herramientas quedaron enlazadas.

### 4. Conocimiento (5 minutos)

Sigue `conocimiento/CONOCIMIENTO.md`: crea las 4 bases en
**Workspace > Knowledge**, sube cada carpeta con **Upload directory**,
espera a que se indexen y enlaza a cada modelo las bases que indica la
guía. En un chat suelto se adjuntan escribiendo `#`.

### 5. Prompts (1 minuto)

En **Workspace > Prompts**, abre el menú junto a **+** y elige
**Import JSON**. Sube `prompts/prompts-gothan.json`: entran los 13 de
una vez, privados para ti. Se usan escribiendo su comando en el chat
(`/depurar`, `/investigar`, `/redactar`...) y rellenando el formulario.
Si un comando ya existiera en tu instancia, ese se salta y el resto
entra igual.

## Seguridad

- Las herramientas ejecutan Python en tu servidor: por eso son cortas,
  sin dependencias nuevas y sin claves. Léelas antes de guardarlas; son
  tuyas.
- **GitHub público** solo lee repositorios públicos, sin token, y solo
  puede hablar con `api.github.com`.
- **Búsqueda web general** busca en Bing/DuckDuckGo/Google News/
  StackOverflow/GitHub sin claves, y su `leer` solo descarga URL
  públicas: localhost y red local quedan bloqueados, también vía
  redirecciones.
- **Estado de Ollama** solo hace GET de lectura (`/api/version`,
  `/api/ps`, `/api/tags`): no descarga, no borra, no carga modelos.
- **Utilidades deterministas** no toca red ni disco.
- No metas tokens en las Valves: se guardan en texto plano por defecto.
- Si algún día activas el Tool Sandbox, estas herramientas dejan de
  funcionar tal cual (usan `urllib`): habría que adaptarlas.

## Seguridad anti-filtraciones

`SEGURIDAD.md`: separación por modelo, guardia en las herramientas que
bloquea consultas con código o secretos, ajustes de la instancia y la
opción de red. La skill `anti-filtraciones` va enlazada en todos los
modelos.

## Orquestador

`modelos/ORQUESTADOR.md` crea el modelo principal de enrutamiento que
redirige cada mensaje a Arquitecto, Programador, Revisor, Investigador,
Web Access o Ciri según patrones y condiciones.

## Guardado automático en conocimiento

La herramienta **Guardar en conocimiento** + la skill `guardar-conocimiento`
hacen que Arquitecto, Investigador, Ciri y Web Access guarden solos lo útil
y duradero en la base que encaje, creando una base nueva si el tema no va
en ninguna. Necesita una API key de tu cuenta: créala en **Settings >
Account > API Keys** y pégala en las Valves de la herramienta; si la URL
por defecto (`http://localhost:8080`) no responde, ajusta `base_url` a
como se vea Open WebUI desde su propio proceso.

## Qué no hace este pack

- No crea modelos base nuevos ni descarga pesos: los modelos
  personalizados usan los que ya tienes (Cascade-3, Qwen4 uncensored,
  Glimmer uncensored de AtomicChat, Gemma 4, Qwen 2.5/3).
- No conecta ningún MCP por sí solo. La única excepción decidida es el
  Firecrawl keyless de `mcp/FIRECRAWL.md`, que conectas tú a mano.
