# Winter Party 2026: medalla impresa a dos colores

Medalla de **41,25 × 2,4 mm** con pestaña para anilla (agujero de 3,5 mm).
**14 por cama** en la Bambu A1 mini, sin torre de purga.

![las dos versiones](screenshot.png)

- **Frente:** el arte de `badge-evento-winter-party-2026.png`.
- **Dorso:** el QR de reclamación (`HTTPS://MEMBER.MKSMAD.ORG/Q/MXS515E4CB`).

En cada cara el fondo es del color del cuerpo y los detalles (anillo, texto,
copo, chispas, QR y borde del dorso) van en el otro color, enrasados 0,6 mm
(3 capas de 0,2 mm). Hay dos versiones con la misma geometría:

| Cama completa | Medalla suelta | Cuerpo | Detalles |
|---|---|---|---|
| `plate-a1mini-14-amarillo-negro.3mf` | `winter-party-2026-amarillo-negro.3mf` | amarillo | negro |
| `plate-a1mini-14-negro-amarillo.3mf` | `winter-party-2026-negro-amarillo.3mf` | negro | amarillo |

En las dos, **filamento 1 = amarillo y filamento 2 = negro**: el emparejamiento
con el AMS es el mismo.

## Impresión

Abre el 3MF en OrcaSlicer o Bambu Studio y acepta cargar los ajustes del
proyecto:

- **Bambu Lab A1 mini 0.4**, proceso **0.20mm Standard @BBL A1M** con dos
  cambios: **sin torre de purga** y perímetros **Arachne**. Los perfiles de
  Bambu usan *classic* por defecto, y Arachne hace falta para los trazos finos.
- Placa **PEI texturizada** (cama a 65 °C).
- El frente va boca abajo sobre la cama y el QR queda arriba.

Laminado con OrcaSlicer 2.5.3:

| | |
|---|---|
| Capas | 12 de 0,2 mm |
| Cambios de color | 7 por cama: capas 1–3 y 10–12 |
| Tiempo | ~2 h 55 min la cama de 14 |
| Filamento | ~35 g del color del cuerpo + ~9 g del otro, por cama |

### Si cargas los STL sueltos

`body.stl` y `details.stl` cargados por separado son dos objetos que ocupan el
mismo sitio: el laminador avisa de «regiones flotantes» y de colisión. Usa los
3MF. Si no queda otra, cárgalos a la vez y responde **sí** a «¿un solo objeto
con varias partes?», o selecciona los dos y usa *Ensamblar*.

## El QR

- URL corta toda en mayúsculas → modo alfanumérico → QR versión 2 de **25×25
  módulos** con corrección de errores M (15 %).
- El fondo del dorso hace de margen. El QR se agranda hasta dejar un módulo de
  margen en las esquinas. A 41,25 mm sale un módulo de **1,05 mm**.
- Prueba de lectura con zxing-cpp sobre la geometría real: lee con ±0,3 mm de
  desviación del borde entre colores.
- En **negro-amarillo el QR va invertido** (claro sobre oscuro). Lo leen las
  cámaras de iPhone y Android actuales, pero algunas apps antiguas no.
- La medalla de prueba (34 mm, amarillo-negro) se leyó bien con el móvil.

## El frente

`generate.py` engrosa los trazos y huecos más finos que **0,65 mm**: en la
prueba a 34 mm no todos los detalles finos se marcaron bien. Luego suaviza el
contorno unos 0,04 mm para quitar los bultos que deja el engrosado.

## Camas llenas en la A1 mini (180×180 mm)

Diámetro máximo para cada número de piezas por cama (sin torre, 3 mm entre
piezas y de margen; búsqueda con `bed_layout.py`):

| Por cama | Diámetro máximo |
|---:|---:|
| 20 | 34 mm |
| 18 | 35,75 mm |
| 16 | 36,75 mm |
| 15 | 37,5 mm |
| **14** | **41,25 mm** |
| 12 | ≥ 45 mm |

## Ficheros y regeneración

| Fichero | Qué es |
|---------|--------|
| `winter-party-2026.scad` | Modelo paramétrico (`part = "body" \| "details" \| "all"`). |
| `generate.py` | Genera `front.scad` (arte) y `qr.scad` (QR) para un diámetro. |
| `bed_layout.py` | Calcula la colocación en la cama (`layout-*.json`). |
| `make3mf.py` | Monta los 3MF de Orca (`--negro` para la versión negro-amarillo). |
| `orca_project_settings.json` | Ajustes de proyecto que van dentro de los 3MF. |

```sh
python generate.py --diameter 41.25     # pillow, numpy, opencv-python, scikit-image, qrcode
openscad -o body.stl    -D 'part="body"'    winter-party-2026.scad
openscad -o details.stl -D 'part="details"' winter-party-2026.scad
python bed_layout.py 3 0 41.25 layout-a1mini-14.json   # shapely
python make3mf.py layout-a1mini-14.json                # amarillo-negro
python make3mf.py --negro layout-a1mini-14.json        # negro-amarillo
```
