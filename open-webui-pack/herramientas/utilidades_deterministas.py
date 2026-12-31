"""
title: Utilidades deterministas
description: Hashes, validación de JSON, conteos y slugs exactos, sin que el modelo tenga que inventarlos.
version: 1.0.0
author: Gothan
"""

import hashlib
import json
import re
import unicodedata


class Tools:
    def __init__(self):
        pass

    async def hash_texto(self, texto: str, algoritmo: str = "sha256") -> str:
        """
        Calcula el hash exacto de un texto en UTF-8.
        :param texto: Texto exacto del que calcular el hash
        :param algoritmo: sha256, sha1 o md5
        """
        algoritmo = algoritmo.strip().lower()
        if algoritmo not in ("sha256", "sha1", "md5"):
            return "Algoritmo no soportado. Usa sha256, sha1 o md5."
        resumen = hashlib.new(algoritmo, texto.encode("utf-8")).hexdigest()
        return f"{algoritmo}: {resumen}"

    async def validar_json(self, texto: str) -> str:
        """
        Comprueba si un texto es JSON válido y, si lo es, lo devuelve formateado.
        :param texto: Texto JSON a validar
        """
        try:
            datos = json.loads(texto)
        except json.JSONDecodeError as error:
            return (
                f"JSON no válido: {error.msg} en la línea {error.lineno}, "
                f"columna {error.colno}."
            )
        formateado = json.dumps(datos, ensure_ascii=False, indent=2)
        if len(formateado) > 8000:
            formateado = formateado[:8000] + "\n... (recortado)"
        return "JSON válido:\n" + formateado

    async def analizar_texto(self, texto: str) -> str:
        """
        Cuenta caracteres, palabras, líneas y estima los tokens de un texto.
        :param texto: Texto a analizar
        """
        caracteres = len(texto)
        palabras = len(texto.split())
        lineas = texto.count("\n") + 1 if texto else 0
        # Estimación gruesa: unos 4 caracteres por token en español/código.
        tokens_aprox = round(caracteres / 4)
        return (
            f"Caracteres: {caracteres}\nPalabras: {palabras}\n"
            f"Líneas: {lineas}\nTokens aproximados: {tokens_aprox}"
        )

    async def generar_slug(self, texto: str) -> str:
        """
        Convierte un título en un slug en minúsculas con guiones, sin acentos.
        :param texto: Título a convertir
        """
        sin_acentos = (
            unicodedata.normalize("NFKD", texto)
            .encode("ascii", "ignore")
            .decode("ascii")
        )
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", sin_acentos).strip("-").lower()
        return slug or "slug-vacio"

    async def extraer_urls(self, texto: str) -> str:
        """
        Extrae las URLs http y https que aparezcan en un texto, sin repetirlas.
        :param texto: Texto del que extraer las URLs
        """
        urls = []
        for url in re.findall(r"https?://[^\s<>\"')\]]+", texto):
            url = url.rstrip(".,;:")
            if url not in urls:
                urls.append(url)
        if not urls:
            return "No encontré ninguna URL en el texto."
        return "\n".join(f"- {url}" for url in urls[:50])
