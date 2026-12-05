#!/usr/bin/env python3
"""Comparacion CIS-style ANTES/DESPUES para R1 y SW-20240860.

IMPORTANTE:
Los archivos *_before.txt son una linea base RECONSTRUIDA segun la descripcion
del usuario de que ambos dispositivos estaban inicialmente sin hardening.
No son capturas originales de running-config. El informe lo declara expresamente.
Esta evaluacion personalizada no es CIS-CAT oficial.
"""
from pathlib import Path
import re, csv
from datetime import datetime

BASE = Path(__file__).resolve().parent
DEVICES = {
    "R1-20240860": ("R1_before.txt", "R1_after.txt"),
    "SW-20240860": ("SW-20240860_before.txt", "SW-20240860_after.txt"),
}

def vty_sections(config):
    sections, current = [], None
    for line in config.splitlines():
        if re.match(r"^\s*line\s+vty\b", line, re.I):
            if current is not None:
                sections.append("\n".join(current))
            current = [line]
        elif current is not None:
            if line.strip() and not line.startswith((" ", "\t")) and not line.lstrip().startswith("!"):
                sections.append("\n".join(current))
                current = None
            else:
                current.append(line)
    if current is not None:
        sections.append("\n".join(current))
    return sections

def has(config, pattern):
    return bool(re.search(pattern, config, re.I | re.M))

def has_in_all_vty(config, pattern):
    sections = vty_sections(config)
    return bool(sections) and all(has(section, pattern) for section in sections)

def timeout_ok(section):
    m = re.search(r"(?m)^\s*exec-timeout\s+(\d+)\s+(\d+)\s*$", section, re.I)
    return bool(m) and int(m.group(1))*60 + int(m.group(2)) <= 300

def evaluate(config):
    sections = vty_sections(config)
    return [
        ("01", "SSH version 2", has(config, r"^\s*ip ssh version 2\s*$")),
        ("02", "Autenticacion local en todas las VTY", has_in_all_vty(config, r"^\s*login local\s*$")),
        ("03", "Solo SSH permitido en todas las VTY", has_in_all_vty(config, r"^\s*transport input ssh\s*$")),
        ("04", "Timeout VTY de 5 minutos o menos", bool(sections) and all(timeout_ok(s) for s in sections)),
        ("05", "Bloqueo 3 intentos / 60 s / 120 s", has(config, r"^\s*login block-for 120 attempts 3 within 60\s*$")),
        ("06", "HTTP y HTTPS administrativos deshabilitados",
         has(config, r"^\s*no ip http server\s*$") and has(config, r"^\s*no ip http secure-server\s*$")),
    ]

def main():
    report = [
        "INFORME COMPARATIVO DE HARDENING CIS-STYLE",
        "Equipos: R1-20240860 y SW-20240860",
        "Generado: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "",
        "METODOLOGIA Y LIMITACIONES:",
        "La etapa ANTES es una linea base RECONSTRUIDA a partir de la indicacion del usuario",
        "de que los dispositivos estaban inicialmente sin hardening.",
        "No se dispone de archivos originales de show running-config anteriores a los cambios.",
        "Por tanto, los resultados ANTES representan el estado inicial descrito, no una captura historica.",
        "La etapa DESPUES se analiza con la evidencia actual suministrada para cada dispositivo.",
        "Este es un script personalizado CIS-style, no un escaneo oficial CIS-CAT ni certificacion CIS.",
        "El analisis de texto no prueba conectividad ni autenticacion efectiva.",
        ""
    ]
    rows = []
    for device, (before_name, after_name) in DEVICES.items():
        before_path, after_path = BASE / before_name, BASE / after_name
        for p in (before_path, after_path):
            if not p.exists():
                raise SystemExit(f"Falta {p.name}. Coloca los cuatro archivos junto al script.")
        before = before_path.read_text(encoding="utf-8", errors="replace")
        after = after_path.read_text(encoding="utf-8", errors="replace")
        bres, ares = evaluate(before), evaluate(after)
        report += ["="*66, f"EQUIPO: {device}", "-"*66,
                   f"{'CONTROL':48} {'ANTES':10} {'DESPUES':10}"]
        for b, a in zip(bres, ares):
            code, name, bok = b
            aok = a[2]
            bs = "CUMPLE" if bok else "NO CUMPLE"
            ass = "CUMPLE" if aok else "NO CUMPLE"
            report.append(f"{code}. {name:45} {bs:10} {ass:10}")
            rows.append({"Equipo": device, "Control": code, "Recomendacion": name,
                         "Antes": bs, "Despues": ass,
                         "Nota": "ANTES reconstruido; no es captura original"})
        bp, ap = sum(x[2] for x in bres), sum(x[2] for x in ares)
        report += ["", f"Resumen {device}: ANTES {bp}/6 | DESPUES {ap}/6", ""]
    report += [
        "CONCLUSION:",
        "La comparacion muestra los controles descritos como ausentes en la linea base inicial",
        "y presentes en la evidencia de configuracion actual cuando corresponda.",
        "La etapa ANTES es reconstruida y debe presentarse como tal en el video y README."
    ]
    (BASE / "CIS_Hardening_Report.txt").write_text("\n".join(report), encoding="utf-8")
    with (BASE / "CIS_Hardening_Results.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print("\n".join(report))
    print("\nGenerados: CIS_Hardening_Report.txt y CIS_Hardening_Results.csv")

if __name__ == "__main__":
    main()
