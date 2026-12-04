# Misterchire: lista AceStream actualizable

Convierte el catálogo público que utiliza [Misterchire](https://www.misterchire.com/)
en una M3U. No necesita instalar un navegador ni abrir reproducciones.

La lista prevista para la suscripción del servidor es:

```
https://raw.githubusercontent.com/titoflorenn/MisterChire-AcestreamLista/main/canales.m3u
```

El actualizador consulta `https://www.misterchire.com/catalogo.json` cada tres
horas. Admite únicamente enlaces AceStream de 40 caracteres hexadecimales y
conserva una sola entrada por identificador, aunque cambie el nombre o las
mayúsculas. No mezcla identificadores distintos del mismo canal o calidad.

Las 53 variantes publicadas revisadas corresponden a 52 canales. El archivo
`channel-names.json` conserva el nombre oficial y el logo original de cada uno;
no se altera la calidad ni el país expresamente indicado. Los logos se sirven
desde este mismo repositorio con nombres basados en SHA-256. Una etiqueta futura
sin revisión conserva su nombre publicado y no recibe una identidad ni un logo
inventados. El catálogo inicial tiene 109 enlaces válidos.

Si la respuesta falla, está vacía, tiene menos de 12 fuentes o pierde más del
70 % de la lista anterior, se conserva la última M3U válida. Un contenido sin
cambios no genera commits. Las sustituciones locales son atómicas. GitHub Actions
solo puede publicar cambios en `canales.m3u`; el código, las correspondencias y
los logos se revisan de forma separada.

```sh
python -m unittest -v
python actualizar.py
```

Solo usa la biblioteca estándar de Python. La generación de la lista no afirma
que cada enlace esté reproduciendo vídeo en ese momento y no realiza pruebas de
reproducción. La aplicación que combine varias listas debe deduplicar también
sus identificadores entre proveedores.

## Procedencia de los logos

Los archivos son copias originales verificadas por SHA-256, sin editar imágenes.
Se utilizan como identificación de sus respectivos canales o servicios; sus
marcas pertenecen a los titulares correspondientes. `logo-provenance.json`
registra las fuentes verificadas disponibles. La revisión de Azteca 7, NBC Sports
y NBA League Pass utiliza el árbol público fijado de `tv-logo/tv-logos`; el logo
de Azteca Deportes procede de Wikimedia Commons, que atribuye su autoría a TV
Azteca. NBA League Pass no se identifica con NBA TV, ni NBC Sports con NBCSN.
