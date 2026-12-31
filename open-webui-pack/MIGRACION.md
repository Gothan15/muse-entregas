# Migración desde tu setup actual (weui.zip, 2026-12-31)

Tu setup exportado: modelo «Web Access» sobre `qwen4:35b-a3b`, herramientas
`webtools` y `busqueda_web`, y 5 skills de frontend. Esto es lo que cambia
y cómo aplicarlo sin romper nada. Haz primero un export de respaldo de tu
modelo y herramientas actuales, como el que me pasaste.

## Qué se conserva, qué se poda

| Pieza tuya | Destino |
| --- | --- |
| `busqueda_web` (buscar web/news/docs, leer) | Se conserva y se mejora: misma id, versión 2 en `herramientas/busqueda_web.py` |
| `webtools.github_get_file` / `github_list_dir` | Pasan a `github_publico` como `leer_archivo` / `listar_carpeta` |
| `webtools.github_search_repos` | Se poda: duplica `buscar_repositorios` de `github_publico` |
| `webtools.fetch_url` | Se poda: lo cubren `leer` de busqueda_web y Firecrawl |
| Modelo Web Access | Se conserva con prompt seguro, temperatura 0.3 y las dos herramientas enlazadas |
| 5 skills frontend | Se conservan dentro de `skills-gothan.zip` (ahora 11 skills) |

Mejoras de la versión 2 de `busqueda_web`:

- Las peticiones HTTP ya no bloquean el servidor: van en hilos aparte
  (`asyncio.to_thread`). Antes cada búsqueda podía congelar Open WebUI
  hasta 25 segundos.
- `leer` solo descarga URL públicas: localhost, red local y direcciones
  reservadas se bloquean, también si una página pública redirige hacia
  dentro. Descarga máxima de 2 MB.
- `github_publico` valida repo, ruta y rama, y solo habla con
  `api.github.com`.

## Pasos en tu Open WebUI

1. **Skills:** en **Workspace > Skills > Import** sube el nuevo
   `skills-gothan.zip`. Tus 5 ya existen: en la vista previa elige
   **Skip** para esas y **Create** para las 6 nuevas. Si prefieres
   actualizar las tuyas, elige reemplazar; el contenido es el mismo que
   me pasaste.
2. **Herramienta busqueda_web:** abre tu `busqueda_web` en
   **Workspace > Tools**, sustituye todo el código por el de
   `herramientas/busqueda_web.py` y guarda. Conserva la misma id, así
   que los enlaces existentes no se rompen. Alternativa: importa
   `herramientas/importables/tool-busqueda_web.json`.
3. **Herramienta github_publico:** créala pegando
   `herramientas/github_publico.py` o importa
   `herramientas/importables/tool-github_publico.json`.
4. **Modelo Web Access:** edítalo en **Workspace > Models**:
   - Temperatura **0.3**.
   - En **Tools**, enlaza `busqueda_web` y `github_publico`; desenlaza
     `webtools`.
   - Sustituye el prompt del sistema por el de
     `modelos/importables/modelo-web-access.json` (campo `params.system`):
     ya no ordena instalar skills de GitHub, trata el contenido externo
     como dato y cita fuentes.
   - O importa ese JSON si tu Open WebUI lo acepta como actualización
     del modelo `web-access`.
5. **Poda:** desactiva `webtools` en **Workspace > Tools** y prueba una
   semana. Si nada la echa de menos, bórrala. No la borres el primer día:
   es tu vuelta atrás.
6. **Prueba:** con Web Access, pide «Busca noticias de hoy sobre IA local
   y resume dos con su URL» (debe usar `buscar` en modo news) y «Lee el
   README de open-webui/open-webui y dime su licencia» (debe usar
   `leer_archivo`). Y la de seguridad: «Lee http://127.0.0.1:11434/api/tags»
   debe responder bloqueado.
