# Reel «12 uvas, 12 deseos» · Año Nuevo 2027

**Duración:** 40 s · 9:16 · **Archivo:** `reel-12-uvas-2027.mp4` · **Portada:** `portada.png`

## Copy

¿Ya sabes qué pedir con cada uva? 🍇

Te dejo 12 deseos, uno por campanada: bienestar, salud, amor y prosperidad.

Y uno más, de tu cardióloga: cómetelas con calma, una por una. Si hay niños pequeños o abuelitos en la mesa, dales las uvas cortadas a lo largo, en cuatro. 💜

¿Con cuál te quedas? Escríbeme el número 👇
Envíaselo a quien quieres ver bien en 2027.

Y si este año quieres cuidar tu corazón sin miedo y con ciencia, sígueme: aquí te acompaño.

Dra. Jahzeel Valero · Cardióloga

#AñoNuevo #12Uvas #Feliz2027 #SaludCardiovascular #Cardiologa #Venezuela

## Primer comentario (fijado)

Yo me quedo con la 7: que nos sobren los abrazos largos 💜 ¿Y tú?

## Los 12 deseos

| Bienestar | Salud | Amor | Prosperidad |
|---|---|---|---|
| 1. Que duermas rico y despiertes con ganas | 4. Que tu tensión esté tranquila todo el año | 7. Que te sobren los abrazos largos | 10. Que tu trabajo te llene, no que te agote |
| 2. Que te rías hasta que te duela la barriga | 5. Que camines más, aunque sean diez minutos | 8. Que haya más sobremesas con los tuyos | 11. Que nunca falte el pan ni con quién compartirlo |
| 3. Que tengas un ratico de calma cada día | 6. Que te hagas ese chequeo pendiente | 9. Que te quieras bonito, tal como eres | 12. Que tu corazón esté sano para disfrutarlo todo |

## Regenerar el video

`python3 audio.py a.wav && node render.js frames cuadros`, y luego:

`ffmpeg -framerate 30 -i cuadros/f%05d.jpg -i a.wav -af loudnorm=I=-15:TP=-1.5 -pix_fmt yuv420p -c:v libx264 -crf 17 -c:a aac reel-12-uvas-2027.mp4`
