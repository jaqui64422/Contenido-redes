# Reel Lp(a): edición dinámica (OODA)

Toma única de 45,5 s, cámara frontal, 1080×1920.

## Observar
- Habla continua, sin pausas muertas: no hace falta recortar silencios.
- Plano fijo de busto; la zona del cuadro y la pared, arriba, queda libre para los rótulos.
- Gancho hablado: «Tu colesterol LDL o malo puede salir perfecto y aún así no contarte toda la historia…».

## Orientar
- En los reels anteriores, la mayoría del público se iba en los primeros 5–6 s cuando el gancho era vago.
- Un gancho concreto y práctico retiene más.
- Tono «sin miedo y con ciencia»: calmado, sin alarmar.

## Decidir
| Tiempo | Recurso |
|---|---|
| 0–6,5 s | Gancho en pantalla: «¿Tu colesterol salió perfecto?» → «Puede no contarte toda la historia» |
| 6,6 s | Presentación: «Te presento la Lipoproteína(a)» + píldora «Lp(a)» |
| 10,6 s | «SE HEREDA» / «No baja con dieta ni con ejercicio» |
| 16,5 s | «Más riesgo de infarto» / «aun en personas jóvenes y delgadas» |
| 22 s | «La buena noticia:» + sello inclinado «1 VEZ EN LA VIDA» |
| 25,9 s | ✓ «Lo recomiendan las guías» |
| 28,6 s | «No es una sentencia» / «Es un motivo para cuidarte más» |
| 35 s | Checklist que se va marcando a la par de la voz: Presión · Colesterol LDL · Azúcar · Cigarrillo |
| 39,7 s | «¿Ya te la mediste?» / «Cuéntame en los comentarios» |
| 42,4 s | «En estas fiestas…» / «Envíaselo a tu familia» + firma |

## Actuar
- **Ritmo:** cada frase alterna el encuadre (acercamientos del 100 % al 126 %) con un leve zoom continuo. Así la toma única se siente como varios cortes.
- **Subtítulos:** palabra por palabra en Poppins ExtraBold blanco. Las palabras clave van en oro rosa #C2806F y la palabra que se está diciendo «salta».
- **Rótulos:** colores del logo (ciruela #6A2A68 / #3E1640 y oro rosa), con Cormorant Garamond en cursiva, Cinzel y Poppins.
- **Detalles:** una barra de progreso en oro rosa arriba y un «pop» suave cada vez que entra un rótulo.
- **Audio:** voz comprimida y normalizada a −14 LUFS, con espacio para música baja de Instagram.

Para volver a generar el video: primero procesa la voz por separado con `loudnorm` y guárdala en `in/voz.wav` (así no se corta el final del audio); después ejecuta `python3 montaje.py salida.mp4`.
