# Pixel Runner

Endless runner minimalista inspirado en el dinosaurio de Chrome — pero el protagonista es **un pixel** que cambia de color cada vez que subís de nivel: arranca casi negro (invisible sobre el fondo oscuro) y a medida que progresás se va aclarando hasta llegar a blanco puro en el nivel 10.

## Requisitos

- Python 3.8+
- pygame 2.5+

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecutar

```bash
python pixel_runner.py
```

## Controles

- `Espacio` o `↑` saltar (también empieza la partida)
- `P` pausa
- `R` reiniciar
- `Enter` reiniciar tras Game Over
- `Esc` salir

## Mecánicas

- La velocidad sube progresivamente con el tiempo (hasta un cap de 12 px/frame)
- Cada **200 puntos** subís un nivel y el pixel se aclara un paso
- El score sube proporcional a la velocidad — correr rápido rinde más
- Niveles: 1 → 10, después del 10 el pixel queda blanco fijo
- HI score se mantiene en memoria durante la sesión

## Detalle visual

- Fondo con gradiente vertical y estrellas con parallax
- Suelo con doble línea de dashes a distinta velocidad (parallax)
- Glow azul constante alrededor del pixel para que sea localizable incluso cuando está casi negro
- HUD con score, level, hi-score y un swatch del color actual
