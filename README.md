# BitBastion CTF — Challenges

*[Español más abajo](#español) / [Spanish below](#español)*

A collection of **77 security challenges** (8350 points total) across
Web, Crypto, Forensics, Misc, OSINT, Reversing and Steganography. Flags look like
`BitBastion{...}`.

Challenges are organized by edition in `ediciones/2026-2/`, one folder per
category. Each non-web challenge is a self-contained folder with just its files. The web
challenges run locally with Docker Compose.

## Running the web challenges

Requires [Docker](https://www.docker.com/) (Desktop on Windows/macOS, Engine + Compose on Linux).

**Windows (PowerShell):**
```powershell
cd ediciones/2026-2/web
copy .env.example .env
docker compose up -d --build
```

**macOS / Linux (bash/zsh):**
```bash
cd ediciones/2026-2/web
cp .env.example .env
docker compose up -d --build
```

Each challenge is its own container on its own port (see the Port column in the table
below, or `docker-compose.yml`). Stop everything with `docker compose down`.

## Running the other categories

No Docker needed: open the category folder and work with the files inside it.

## Challenges

| Category | Challenge | Path | Difficulty | Points | Port |
|---|---|---|---|---|---|
| Crypto | Ave, César | `ediciones/2026-2/crypto/01-cesar` | Easy | 50 | — |
| Crypto | Cebolla | `ediciones/2026-2/crypto/02-capas` | Easy | 50 | — |
| Crypto | Le Chiffre | `ediciones/2026-2/crypto/03-vigenere` | Medium | 100 | — |
| Crypto | Exclusivo | `ediciones/2026-2/crypto/04-xor` | Hard | 150 | — |
| Crypto | Tres es multitud | `ediciones/2026-2/crypto/05-rsa` | Hard | 150 | — |
| Crypto | Tres candados, tres algoritmos | `ediciones/2026-2/crypto/06-hashes` | Medium | 100 | — |
| Crypto | Primos clonados | `ediciones/2026-2/crypto/07-modulo-compartido` | Insane | 300 | — |
| Crypto | Transformación afín | `ediciones/2026-2/crypto/08-afin` | Easy | 50 | — |
| Crypto | Exponente pequeño | `ediciones/2026-2/crypto/09-cubica` | Medium | 100 | — |
| Crypto | La clave se repite | `ediciones/2026-2/crypto/10-repetida` | Medium | 100 | — |
| Forense | Cabecera rota | `ediciones/2026-2/forense/01-cabecera` | Easy | 50 | — |
| Forense | Censura fallida | `ediciones/2026-2/forense/02-censura` | Medium | 100 | — |
| Forense | Git olvidadizo | `ediciones/2026-2/forense/03-git` | Medium | 100 | — |
| Forense | Captura | `ediciones/2026-2/forense/04-captura` | Hard | 150 | — |
| Forense | Rastro en los logs | `ediciones/2026-2/forense/05-logs` | Hard | 150 | — |
| Forense | Volcado sospechoso | `ediciones/2026-2/forense/06-volcado` | Hard | 150 | — |
| Forense | Factura adjunta | `ediciones/2026-2/forense/07-correo` | Medium | 100 | — |
| Forense | Papelera de reciclaje | `ediciones/2026-2/forense/08-papelera` | Medium | 100 | — |
| Forense | Acta con metadatos | `ediciones/2026-2/forense/09-pdf` | Medium | 100 | — |
| Forense | Fila fantasma | `ediciones/2026-2/forense/10-sqlite` | Medium | 100 | — |
| Misc | Bienvenida | `ediciones/2026-2/misc/00-bienvenida` | Easy | 50 | — |
| Misc | Señales | `ediciones/2026-2/misc/01-morse` | Easy | 50 | — |
| Misc | Caja fuerte | `ediciones/2026-2/misc/02-zip` | Easy | 50 | — |
| Misc | Escanéame | `ediciones/2026-2/misc/03-codigoqr` | Easy | 50 | — |
| Misc | Firmware fosilizado | `ediciones/2026-2/misc/04-brainfuck` | Medium | 100 | — |
| Misc | Capa sobre capa | `ediciones/2026-2/misc/05-codificaciones` | Easy | 50 | — |
| Misc | Compresión rusa | `ediciones/2026-2/misc/06-anidado` | Medium | 100 | — |
| Misc | Marcando a ciegas | `ediciones/2026-2/misc/07-dtmf` | Medium | 100 | — |
| Misc | Mensaje en relieve | `ediciones/2026-2/misc/08-braille` | Easy | 50 | — |
| Misc | Aviso del club | `ediciones/2026-2/misc/09-cifra-nula` | Easy | 50 | — |
| Misc | Falsa alarma | `ediciones/2026-2/misc/10-extension-mentirosa` | Easy | 50 | — |
| OSINT | El rastro de @n0ctav3la | `ediciones/2026-2/osint/01-rastro` | Medium | 100 | — |
| OSINT | ¿Dónde estoy? | `ediciones/2026-2/osint/02-donde-estoy` | Hard | 150 | — |
| OSINT | Créditos de la foto | `ediciones/2026-2/osint/03-exif` | Easy | 50 | — |
| OSINT | Coartadas con husos horarios | `ediciones/2026-2/osint/04-horario` | Hard | 150 | — |
| Reversing | Bóveda | `ediciones/2026-2/reversing/01-strings` | Easy | 50 | — |
| Reversing | Serpiente | `ediciones/2026-2/reversing/02-python` | Easy | 50 | — |
| Reversing | Crackme | `ediciones/2026-2/reversing/03-crackme` | Hard | 150 | — |
| Reversing | Solo el .pyc | `ediciones/2026-2/reversing/04-bytecode` | Medium | 100 | — |
| Reversing | El oráculo | `ediciones/2026-2/reversing/05-oraculo` | Insane | 300 | — |
| Reversing | La máquina | `ediciones/2026-2/reversing/06-maquina` | Hard | 150 | — |
| Reversing | Activa tu licencia | `ediciones/2026-2/reversing/07-licencia` | Medium | 100 | — |
| Stego | Metadatos | `ediciones/2026-2/stego/01-metadatos` | Easy | 50 | — |
| Stego | Casi invisible | `ediciones/2026-2/stego/02-invisible` | Easy | 50 | — |
| Stego | Matrioska | `ediciones/2026-2/stego/03-matrioska` | Easy | 50 | — |
| Stego | El bit menos importante | `ediciones/2026-2/stego/04-lsb` | Hard | 150 | — |
| Stego | Espectro | `ediciones/2026-2/stego/05-espectro` | Hard | 150 | — |
| Stego | Emoji con equipaje | `ediciones/2026-2/stego/06-emoji` | Hard | 150 | — |
| Stego | Transparencia | `ediciones/2026-2/stego/07-alfa` | Medium | 100 | — |
| Stego | Acta en blanco | `ediciones/2026-2/stego/08-espacios` | Hard | 150 | — |
| Stego | Capítulo extra | `ediciones/2026-2/stego/09-chunk-png` | Medium | 100 | — |
| Stego | Nota de voz | `ediciones/2026-2/stego/10-metadatos-wav` | Medium | 100 | — |
| Stego | Chat sospechoso | `ediciones/2026-2/stego/11-zero-width` | Easy | 50 | — |
| Web | Inspector | `localhost:8001` | Easy | 50 | 8001 |
| Web | Robots | `localhost:8002` | Easy | 50 | 8002 |
| Web | Galletas | `localhost:8003` | Medium | 100 | 8003 |
| Web | Login | `localhost:8004` | Hard | 150 | 8004 |
| Web | BitNotas | `localhost:8005` | Hard | 150 | 8005 |
| Web | Solo socios | `localhost:8006` | Medium | 100 | 8006 |
| Web | BitTienda | `localhost:8007` | Medium | 100 | 8007 |
| Web | Documentos | `localhost:8008` | Hard | 150 | 8008 |
| Web | Diagnóstico de red | `localhost:8009` | Hard | 150 | 8009 |
| Web | Pase digital | `localhost:8010` | Hard | 150 | 8010 |
| Web | La Fortaleza | `localhost:8011` | Insane | 300 | 8011 |
| Web | Salida segura | `localhost:8012` | Easy | 50 | 8012 |
| Web | Tu perfil | `localhost:8013` | Medium | 100 | 8013 |
| Web | Acceso del club | `localhost:8014` | Medium | 100 | 8014 |
| Web | ¿Eres socio? | `localhost:8015` | Hard | 150 | 8015 |
| Web | El pase VIP | `localhost:8016` | Hard | 150 | 8016 |
| Web | Despliegue descuidado | `localhost:8017` | Medium | 100 | 8017 |
| Web | Vista previa | `localhost:8018` | Medium | 100 | 8018 |
| Web | Ficha de socio | `localhost:8019` | Hard | 150 | 8019 |
| Web | Buscador curioso | `localhost:8020` | Medium | 100 | 8020 |
| Web | Libro de visitas | `localhost:8021` | Medium | 100 | 8021 |
| Web | Tarjeta de bienvenida | `localhost:8022` | Hard | 150 | 8022 |
| Web | Preferencias | `localhost:8023` | Hard | 150 | 8023 |
| Web | Foto de perfil | `localhost:8024` | Medium | 100 | 8024 |

## Credits

Benjamin Rivera (**b4rp**) and Miguel Obanos (**whispxr**).

---

## Español

Una colección de **77 retos de seguridad** (8350 puntos en total), repartidos
en Web, Crypto, Forense, Misc, OSINT, Reversing y Stego. Las flags tienen el formato
`BitBastion{...}`.

Los retos están organizados por edición en `ediciones/2026-2/`, una carpeta por
categoría. Cada reto que no es web es una carpeta autocontenida con solo sus archivos. Los
retos web se levantan en local con Docker Compose.

### Levantar los retos web

Necesitas [Docker](https://www.docker.com/) (Desktop en Windows/macOS, Engine + Compose en Linux).

**Windows (PowerShell):**
```powershell
cd ediciones/2026-2/web
copy .env.example .env
docker compose up -d --build
```

**macOS / Linux (bash/zsh):**
```bash
cd ediciones/2026-2/web
cp .env.example .env
docker compose up -d --build
```

Cada reto tiene su propio contenedor en su propio puerto (columna "Port" de la tabla
de abajo, o en el `docker-compose.yml`). Para apagarlo todo: `docker compose down`.

### Las demás categorías

No necesitan Docker: abre la carpeta de la categoría y trabaja con los archivos que trae.

### Créditos

Benjamin Rivera (**b4rp**) y Miguel Obanos (**whispxr**).
