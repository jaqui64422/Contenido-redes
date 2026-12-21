# Carruseles

Generador de carruseles para Instagram (1080 × 1350, 4:5) con los colores y tipografías del logo nuevo
(ciruela, oro rosa, Cormorant Garamond, Cinzel y Poppins).

## Cómo se usa

1. Copia `_plantilla/` con el nombre del tema (p. ej., `carruseles/cafe-y-corazon/`).
2. Escribe las láminas en `carrusel.md`.
3. Genera las imágenes:

   ```bash
   node carruseles/motor/generar.js carruseles/cafe-y-corazon/carrusel.md
   ```

   Las láminas salen en `salida/` (`lamina-01.png`, …), con `vista-general.png` para ver todo el
   carrusel de un vistazo y `copy.txt` con el texto de la publicación.
   Con `--revisar` solo revisa el texto, sin generar imágenes.

## Tipos de lámina

| Tipo | Para qué | Campos |
|---|---|---|
| `portada` | El gancho | `sticker`, `titulo`, `subtitulo`, `insignia` |
| `idea` | Una idea por lámina | `etiqueta`, `titulo`, `texto`, `nota` |
| `lista` | Pasos o consejos | `etiqueta`, `titulo`, líneas con `- `, `estilo: numeros`, `nota` |
| `comparar` | Dos columnas | `titulo`, `izq` y `der` como `CABECERA \| subtítulo \| texto` |
| `dato` | Un número grande | `numero`, `titulo`, `texto`, `fuente` |
| `mito` | Mito vs. realidad | `mito`, `realidad`, `nota` |
| `cierre` | Llamado a la acción | `titulo`, `texto`, `accion` (separadas con `\|`), `palabra`, `firma` |

Formato del texto: `**negrita**` (oro rosa), `*cursiva*` (serif elegante), `==resaltado==`.

## Revisión automática

Antes de generar, el programa revisa:

- que el gancho tenga 9 palabras o menos y hable en segunda persona, con una pregunta o un número;
- que no haya palabras alarmistas («muerte», «asesino», «súbita», «nadie te dice»…), para que el gancho atraiga sin asustar;
- que haya entre 6 y 10 láminas y ninguna pase de ~45 palabras;
- que la lámina 2 empiece a cumplir la promesa (Instagram se la vuelve a mostrar a quien no deslizó);
- que el cierre pida una acción, idealmente un **envío** a alguien concreto.

Todas las láminas llevan el número (`3/9`), una barra de progreso y «Desliza →» para empujar a terminar el carrusel.

## Ejemplo

`arriba-o-abajo/` es el carrusel del tema del reel sistólica vs. diastólica.
