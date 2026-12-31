# Orquestador (modelo principal)

El Orquestador es un **modelo de enrutamiento**: aparece en el selector como
uno más, pero cada mensaje lo responde el modelo especializado que encaje.

## Crear en la interfaz (recomendado)

1. Importa antes los modelos de `modelos/importables/modelos-gothan.json`
   (el Orquestador redirige a esos ids).
2. **Settings > Models > Modelos de Enrutamiento > +**
3. Nombre: `Orquestador` · ID: `orquestador`
4. Añade las reglas en este orden (la primera que encaje gana). Pega cada
   patrón tal cual; las condiciones van en lenguaje natural:

| Destino | Patrón (regex) |
|---|---|
| revisor-seguridad | `audita\|auditor[ií]a de seguridad\|vulnerabilidad\|exploit\|inyecci[oó]n (sql\|de comandos)\|xss\|csrf\|es seguro\|revisa la seguridad` |
| web-access | `github\.com\|repositorio de github\|repo de github\|busca en github\|skills? de github` |
| investigador-web | `[uú]ltima versi[oó]n\|noticias\|precio actual\|busca en (la )?web\|investiga\|qu[eé] ha salido\|novedades de` |
| arquitecto | `planifica\|plan de\|arquitectura\|dise[ñn]a el sistema\|c[oó]mo estructuro\|qu[eé] enfoque\|roadmap\|fases del proyecto` |
| programador | ` ``` \|c[oó]digo\|funci[oó]n\|error\|bug\|excepci[oó]n\|stack ?trace\|compila\|script\|refactoriza\|implementa\|depur` |

Condiciones (después de los patrones):

| Destino | Condición |
|---|---|
| revisor-seguridad | El usuario pide revisar la seguridad de código, un script, un plugin o una configuración |
| investigador-web | El usuario pregunta por información actual o externa que hay que buscar y citar |
| arquitecto | El usuario pide planificar, diseñar o decidir la arquitectura de algo antes de implementarlo |
| programador | El usuario pide escribir, corregir o depurar código |

5. **Condition Scoring**: motor **Structured Outputs**, modelo
   `qwen3.5:4b` (pequeño y rápido: solo puntúa, no responde), Threshold 0.5.
6. **Modelo por defecto**: `ciri`, estrategia **First**.
7. Guarda y elige **Orquestador** como modelo principal en tus chats.

## Alternativa por entorno

`modelos/orquestador-router.json` trae la misma configuración para la
variable `ROUTER_MODELS` del contenedor/servicio, si prefieres declararla
en vez de crearla en la interfaz. No uses las dos vías a la vez con el
mismo id.

## Aviso de VRAM

Cada cambio de destino recarga el modelo en la GPU. Para sesiones largas
de un solo tema, elige directamente el modelo especializado; el
Orquestador brilla en chats mixtos y preguntas sueltas.
