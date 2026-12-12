# Imágenes de badges pendientes

_Generado por el portal el 2026-12-12. **No editar a mano**: se reescribe completo en cada sincronización. Los datos de cada badge vienen de la base de datos del portal y están también, en formato máquina, en [`badges.yaml`](badges.yaml)._

Faltan **10** imágenes de **184** badges activos (6 marcadas para regenerar, 4 sin imagen).

## Cómo generar una imagen

### 1. Prompt

El portal compone el prompt juntando estas líneas con saltos de línea, en este orden:

```
<estilo>
Badge title text (must appear exactly): "<nombre del badge>"
Main motif: <pista visual, o la descripción si no hay pista>
<instrucción extra del itinerario, si la hay>
<instrucción extra del badge, si la hay>
<reglas duras>
```

El **estilo** en vigor (`style` en `badges.yaml`):

> Circular maker badge emblem, flat vector style, golden yellow (#F5C400) artwork on a black disc, outer yellow ring with small screw heads, bold sans-serif lettering, high contrast, clean centered composition, no gradients, no photo textures

Las **reglas duras**, literales y no negociables:

> Hard requirements: the badge is a PERFECT CIRCLE (never an ellipse or squashed disc), fully visible and centered with margin around it, on a plain solid black background with nothing else in the frame. Any text must be spelled EXACTLY as given, fully legible, with clean unbroken letterforms. The title appears exactly ONCE, at the top of the badge.

Imágenes de referencia globales (ficheros de este repo, pásalas al modelo si puede: `badge:badge-space-regular`, `badge:badge-miembro-makespace`, `badge:badge-hello-glados`).

### 2. El fichero final

- PNG de **1254×1254** px con **canal alfa**.
- El disco del badge, centrado, de **1180** px de diámetro; todo lo de fuera del círculo, transparente.
- Circularidad mínima **0.985** (área del disco sobre el área del círculo que lo circunscribe). El portal rechaza por debajo de **0.93** incluso tras reencuadrar.
- El título debe aparecer **una sola vez**, arriba, escrito exactamente igual que en "Título que debe aparecer en la imagen".

Si generas sobre fondo negro (lo que piden las reglas duras), recorta el disco y pégalo centrado en un lienzo transparente antes de guardar — es lo que hace el portal. Los defectos que detecta su control de calidad son: `wrong-size` (no es 1254×1254), `no-transparency` (sin alfa), `empty-image` (lienzo vacío) y `flattened-circle` (elipse).

### 3. Entrega

1. Commitea el PNG en la raíz de este repo con **exactamente** el nombre de "Fichero a crear". El nombre no es decorativo: el portal busca el badge por ese nombre y un typo deja el badge sirviendo un 404.
2. Purga la caché de jsDelivr: `curl https://purge.jsdelivr.net/gh/makespacemadrid/open-badges@main/<fichero>`.
3. Nada más. El portal sincroniza este repo cada hora: en la siguiente pasada descarga el PNG, lo adopta como imagen del badge y actualiza esta lista. Si el badge está marcado **⚠️ Urgente** (sirve un 404 ahora mismo), el purgado del paso 2 lo arregla en el momento sin esperar a la sincronización.

## Pendientes

| Slug | Fichero | Estado |
|------|---------|--------|
| [`badge-community-pillar`](#badge-community-pillar--community-pillar) | `badge-community-pillar.png` | 🔄 regenerar |
| [`badge-community-veteran`](#badge-community-veteran--community-veteran) | `badge-community-veteran.png` | 🔄 regenerar |
| [`badge-first-assembly`](#badge-first-assembly--first-assembly) | `badge-first-assembly.png` | 🔄 regenerar |
| [`badge-gotele-de-oro-2026`](#badge-gotele-de-oro-2026--gotelé-de-oro-2026) | `badge-gotele-de-oro-2026.png` | ❌ pendiente |
| [`badge-hackspace-hero`](#badge-hackspace-hero--hackspace-hero) | `badge-hackspace-hero.png` | 🔄 regenerar |
| [`badge-hackspace-legend`](#badge-hackspace-legend--hackspace-legend) | `badge-hackspace-legend.png` | 🔄 regenerar |
| [`badge-hotfix`](#badge-hotfix--hotfix) | `badge-hotfix.png` | ❌ pendiente |
| [`badge-lo-importante-es-participar-2026`](#badge-lo-importante-es-participar-2026--lo-importante-es-participar-2026) | `badge-lo-importante-es-participar-2026.png` | ❌ pendiente |
| [`badge-retroactive-hero`](#badge-retroactive-hero--retroactive-hero) | `badge-retroactive-hero.png` | ❌ pendiente |
| [`i-break-it-i-fix-it`](#i-break-it-i-fix-it--i-break-it-i-fix-it) | `badge-i-break-it-i-fix-it.png` | 🔄 regenerar |

## Máquinas

### `i-break-it-i-fix-it` — I break it, I fix it

- **Fichero a crear**: `badge-i-break-it-i-fix-it.png`
- **Estado**: 🔄 regenerar
- **Título que debe aparecer en la imagen**: `I break it, I fix it`
- **Categoría**: maquinas

**Motivo del badge** (lo que se le cuenta al socio):

> Cuando fuerzas la maquinaria hasta el límite y más allá, ocurren errores, fallos y espectaculares desemsamblajes no planificados, pero eres capaz de hacerte cargo de ellos y reparar la máquina que acabas de romper.

**Criterios para conseguirlo**:

> Rompe una herramienta del espacio y repárala en el mismo día.

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

## Eventos

### `badge-community-pillar` — Community Pillar

- **Fichero a crear**: `badge-community-pillar.png`
- **Estado**: 🔄 regenerar
- **Título que debe aparecer en la imagen**: `Community Pillar`
- **Categoría**: eventos
- **Itinerario**: `reunion-mensual` (nivel 15) — ver `tracks` en `badges.yaml`

**Motivo del badge** (lo que se le cuenta al socio):

> 15 reuniones. La comunidad lo nota cuando no estás.

**Criterios para conseguirlo**:

> Asistir a 15 reuniones mensuales.

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

### `badge-community-veteran` — Community Veteran

- **Fichero a crear**: `badge-community-veteran.png`
- **Estado**: 🔄 regenerar
- **Título que debe aparecer en la imagen**: `Community Veteran`
- **Categoría**: eventos
- **Itinerario**: `reunion-mensual` (nivel 10) — ver `tracks` en `badges.yaml`

**Motivo del badge** (lo que se le cuenta al socio):

> 10 reuniones. Un pilar de la asamblea mensual.

**Criterios para conseguirlo**:

> Asistir a 10 reuniones mensuales.

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

### `badge-first-assembly` — First Assembly

- **Fichero a crear**: `badge-first-assembly.png`
- **Estado**: 🔄 regenerar
- **Título que debe aparecer en la imagen**: `First Assembly`
- **Categoría**: eventos
- **Itinerario**: `reunion-mensual` (nivel 1) — ver `tracks` en `badges.yaml`

**Motivo del badge** (lo que se le cuenta al socio):

> Asististe a la reunión mensual de la comunidad por primera vez.

**Criterios para conseguirlo**:

> Asistir a 1 reunión mensual.

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

### `badge-gotele-de-oro-2026` — Gotelé de Oro 2026

- **Fichero a crear**: `badge-gotele-de-oro-2026.png`
- **Estado**: ❌ pendiente
- **Título que debe aparecer en la imagen**: `Gotelé de Oro 2026`
- **Categoría**: eventos

**Motivo del badge** (lo que se le cuenta al socio):

> Ganador del concurso navideño de diseño más feo de 2026, temática obras. ¡Enhorabuena, campeón! Ahora toca terminar las obras.

**Criterios para conseguirlo**:

> Ganar el concurso navideño de diseño más feo de 2026 (temática: obras).

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

### `badge-hackspace-hero` — Hackspace Hero

- **Fichero a crear**: `badge-hackspace-hero.png`
- **Estado**: 🔄 regenerar
- **Título que debe aparecer en la imagen**: `Hackspace Hero`
- **Categoría**: eventos
- **Itinerario**: `hack-the-space` (nivel 30) — ver `tracks` en `badges.yaml`

**Motivo del badge** (lo que se le cuenta al socio):

> 30 sesiones de contribución dedicada al espacio.

**Criterios para conseguirlo**:

> Asistir a 30 sesiones de Hack the Space.

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

### `badge-hackspace-legend` — Hackspace Legend

- **Fichero a crear**: `badge-hackspace-legend.png`
- **Estado**: 🔄 regenerar
- **Título que debe aparecer en la imagen**: `Hackspace Legend`
- **Categoría**: eventos
- **Itinerario**: `hack-the-space` (nivel 25) — ver `tracks` en `badges.yaml`

**Motivo del badge** (lo que se le cuenta al socio):

> 25 sesiones. Se cuentan historias de makers como tú.

**Criterios para conseguirlo**:

> Asistir a 25 sesiones de Hack the Space.

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

### `badge-lo-importante-es-participar-2026` — Lo Importante es Participar 2026

- **Fichero a crear**: `badge-lo-importante-es-participar-2026.png`
- **Estado**: ❌ pendiente
- **Título que debe aparecer en la imagen**: `Lo Importante es Participar 2026`
- **Categoría**: eventos

**Motivo del badge** (lo que se le cuenta al socio):

> Participó en el concurso navideño de diseño más feo de 2026, temática obras.

**Criterios para conseguirlo**:

> Presentar un diseño al concurso navideño de diseño más feo de 2026 (temática: obras).

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

## Membresía

### `badge-hotfix` — Hotfix

- **Fichero a crear**: `badge-hotfix.png`
- **Estado**: ❌ pendiente
- **Título que debe aparecer en la imagen**: `Hotfix`
- **Categoría**: membresia

**Motivo del badge** (lo que se le cuenta al socio):

> Detectaste el bug en tus cuotas y lo parcheaste en producción. Todo vuelve a estar en verde.

**Criterios para conseguirlo**:

> Regularizar uno o dos meses de cuota atrasados.

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

### `badge-retroactive-hero` — Retroactive Hero

- **Fichero a crear**: `badge-retroactive-hero.png`
- **Estado**: ❌ pendiente
- **Título que debe aparecer en la imagen**: `Retroactive Hero`
- **Categoría**: membresia

**Motivo del badge** (lo que se le cuenta al socio):

> Viajaste al pasado y arreglaste tus cuentas. El timeline está en orden.

**Criterios para conseguirlo**:

> Regularizar de una vez al menos 3 meses de cuota atrasados.

**Sin pista visual**: no hay `visual` definido para este badge. Deriva el motivo principal de la descripción y los criterios de arriba — un objeto o acción reconocible, no una escena.

## Con imagen en el portal pero sin respaldar aquí

26 badges tienen su imagen en el portal y no en este repo (se subieron a mano o se importaron sin pasar por la sincronización). No hay nada que generar: los recupera el portal en su próxima pasada de backup.

| Slug | Fichero esperado |
|------|------------------|
| `badge-assembly-elder` | `badge-assembly-elder.png` |
| `badge-assembly-legend` | `badge-assembly-legend.png` |
| `badge-can-cnc` | `badge-can-cnc.png` |
| `badge-compulsive-shopper` | `badge-compulsive-shopper.png` |
| `badge-embajador-maker` | `badge-embajador-maker.png` |
| `badge-evento-aniversario2026` | `badge-evento-aniversario2026.png` |
| `badge-evento-codemotion2026` | `badge-evento-codemotion2026.png` |
| `badge-evento-nerdearla2025` | `badge-evento-nerdearla2025.png` |
| `badge-founding-member` | `badge-founding-member.png` |
| `badge-guardian-of-knowledge` | `badge-guardian-of-knowledge.png` |
| `badge-hackspace-immortal` | `badge-hackspace-immortal.png` |
| `badge-hot-pot` | `badge-hot-pot.png` |
| `badge-i-can-laser` | `badge-i-can-laser.png` |
| `badge-i-can-print-resin` | `badge-i-can-print-resin.png` |
| `badge-jack-of-all-trades` | `badge-jack-of-all-trades.png` |
| `badge-maker-101` | `badge-maker-101.png` |
| `badge-petty-cash-rookie` | `badge-petty-cash-rookie.png` |
| `badge-procurer` | `badge-procurer.png` |
| `badge-serial-spender` | `badge-serial-spender.png` |
| `badge-show-and-tell` | `badge-show-and-tell.png` |
| `badge-spendzilla` | `badge-spendzilla.png` |
| `badge-supply-chain-exploit` | `badge-supply-chain-exploit.png` |
| `badge-the-great-flood` | `badge-the-great-flood.png` |
| `eventos-embajador` | `badge-eventos-embajador.png` |
| `eventos-evangelista` | `badge-eventos-evangelista.png` |
| `eventos-primer-paso` | `badge-eventos-primer-paso.png` |