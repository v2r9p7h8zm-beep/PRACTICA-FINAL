# CIS Network Hardening – ITLA

**Proyecto:** CIS Network Hardening  practica final
**Institución:** Instituto Tecnológico de las Américas (ITLA)  
**Área:** Seguridad de Redes  
**Dispositivos:** Router R1-20240860 y Switch SW-20240860

## Video de demostración

**Enlace de YouTube:** https://youtu.be/gWraVu3ua8I

---

## 1. Descripción del proyecto

Este proyecto consiste en la implementación de medidas de seguridad y endurecimiento de infraestructura de red (Network Hardening) sobre dispositivos Cisco, aplicando controles orientados a reducir la exposición a accesos no autorizados y mejorar la seguridad de la administración de los equipos.

El laboratorio fue desarrollado utilizando GNS3 y contempla la configuración de un router Cisco, un switch de capa 2 y equipos finales distribuidos en diferentes segmentos de red.

Se trabajó en la segmentación mediante VLAN, protección del plano de administración, acceso remoto seguro, control de servicios administrativos y mecanismos de protección de la infraestructura.

## 2. Objetivos

- Implementar medidas de hardening en dispositivos Cisco.
- Segmentar la infraestructura mediante VLAN.
- Proteger el acceso administrativo a los dispositivos.
- Configurar mecanismos de autenticación y control de acceso.
- Deshabilitar servicios administrativos innecesarios.
- Verificar las configuraciones de seguridad implementadas.
- Desarrollar un script en Python para evaluar controles de seguridad y generar informes.

## 3. Topología de red

La infraestructura está compuesta por los siguientes dispositivos:

- **R1-20240860:** router Cisco encargado del enrutamiento entre VLAN.
- **SW-20240860:** switch Cisco de capa 2 encargado de la conectividad de los dispositivos finales.
- **PC1:** equipo de usuario conectado a la VLAN 10.
- **PC2 / equipo de administración:** equipo conectado al segmento de administración VLAN 99.
- **WEB-SRV (Ubuntu):** servidor conectado a la VLAN 20.

El router se conecta al switch mediante un enlace troncal 802.1Q que transporta las VLAN configuradas.

### Diagrama de topología

![Topología de red](images/topology.png)

## 4. Tabla de direccionamiento IP

| Dispositivo | Segmento | Dirección IP | Máscara |
|---|---|---|---|
| R1-20240860 | VLAN 10 | 192.168.10.1 | /24 |
| R1-20240860 | VLAN 20 | 192.168.20.1 | /24 |
| R1-20240860 | VLAN 99 | 192.168.99.1 | /24 |
| SW-20240860 | VLAN 99 | 192.168.99.2 | /24 |
| WEB-SRV | VLAN 20 | 192.168.20.20 | /24 |
| PC1 | VLAN 10 | 192.168.10.21 | /24 |
| PC de administración | VLAN 99 | 192.168.99.21 | /24 |

## 5. Segmentación mediante VLAN

Se implementaron cuatro VLAN con funciones diferenciadas:

| VLAN | Nombre | Función |
|---|---|---|
| 10 | USERS | Red de usuarios |
| 20 | SERVERS | Red de servidores |
| 99 | MANAGEMENT | Administración de dispositivos |
| 999 | NATIVE | VLAN nativa del enlace troncal |

El enlace entre el router y el switch utiliza encapsulación IEEE 802.1Q y permite el transporte de las VLAN correspondientes.

### Evidencia de configuración de VLAN

![Configuración de VLAN](images/vlan-configuration.png)

### Evidencia de enlace troncal

![Configuración de trunk](images/trunk-configuration.png)

## 6. Medidas de seguridad implementadas

### 6.1 Acceso administrativo mediante SSH

Se configuró SSH versión 2 para permitir la administración remota segura de los dispositivos.

Se implementó autenticación mediante usuarios locales y se restringió el acceso a las líneas VTY exclusivamente al protocolo SSH.

### 6.2 Gestión de autenticación

Se configuraron cuentas de usuario locales para controlar el acceso administrativo a los dispositivos.

También se habilitó el mecanismo de bloqueo por intentos fallidos de autenticación.

### 6.3 Restricción de acceso remoto

Se configuraron las líneas VTY para utilizar autenticación local y permitir únicamente conexiones SSH.

### 6.4 Tiempo de inactividad

Se estableció un tiempo máximo de inactividad de cinco minutos para las sesiones administrativas.

### 6.5 Bloqueo por intentos fallidos

Se configuró el siguiente control:

- Tiempo de bloqueo: 120 segundos.
- Intentos permitidos: 3.
- Ventana de detección: 60 segundos.

### 6.6 Deshabilitación de servicios administrativos

Se deshabilitaron los servicios HTTP y HTTPS administrativos en ambos dispositivos mediante:

- `no ip http server`
- `no ip http secure-server`

### 6.7 DHCP Snooping

Se implementó DHCP Snooping en las VLAN 10, 20 y 99 para ayudar a prevenir la utilización de servidores DHCP no autorizados.

El puerto troncal hacia el router fue configurado como puerto confiable para este mecanismo.

## 7. Evidencias del hardening

### Router R1-20240860

![Hardening del router](images/router-hardening.png)

### Switch SW-20240860

![Hardening del switch](images/switch-hardening.png)

Las configuraciones completas se encuentran disponibles en la carpeta `configs`.

## 8. Script de evaluación CIS-style

Se desarrolló un script en Python para evaluar seis controles de seguridad en las configuraciones de ambos dispositivos.

Los controles evaluados son:

1. SSH versión 2.
2. Autenticación local en las líneas VTY.
3. Acceso exclusivamente mediante SSH.
4. Tiempo de inactividad de cinco minutos o menos.
5. Bloqueo después de tres intentos fallidos.
6. Deshabilitación de los servicios HTTP y HTTPS administrativos.

El script compara una línea base inicial reconstruida con la configuración actual de los dispositivos.

**Resultados de la evaluación:**

| Dispositivo | Antes | Después |
|---|---:|---:|
| R1-20240860 | 0/6 | 6/6 |
| SW-20240860 | 0/6 | 6/6 |

La línea base inicial fue reconstruida a partir de la descripción del estado inicial de los dispositivos. No se conservaron archivos originales de `show running-config` anteriores a la implementación de las medidas de hardening.

La evaluación corresponde a un análisis personalizado de configuraciones CIS-style. No constituye un escaneo oficial CIS-CAT ni una certificación CIS. Los resultados reflejan la presencia de los comandos evaluados y no verifican por sí solos la conectividad o autenticación efectiva.

### Evidencia del informe

![Resultados del script CIS](images/cis-report.png)

## 9. Estructura del repositorio

```text
CIS-Network-Hardening/
│
├── README.md
│
├── configs/
│   ├── R1-20240860.cfg
│   └── SW-20240860.cfg
│
├── images/
│   ├── topology.png
│   ├── vlan-configuration.png
│   ├── trunk-configuration.png
│   ├── router-hardening.png
│   ├── switch-hardening.png
│   └── cis-report.png
│
└── scripts/
    ├── cis_before_after.py
    ├── R1_before.txt
    ├── SW-20240860_before.txt
    ├── R1_after.txt
    └── SW-20240860_after.txt
```

## 10. Conclusión

El desarrollo de este laboratorio permitió implementar controles de seguridad sobre una infraestructura de red Cisco, aplicando segmentación mediante VLAN, protección del acceso administrativo, autenticación local, restricciones de acceso remoto y deshabilitación de servicios administrativos innecesarios.

Asimismo, se desarrolló una herramienta en Python para evaluar automáticamente seis controles de seguridad y generar informes en formatos TXT y CSV.

La documentación, las configuraciones y las evidencias del proyecto se encuentran organizadas en este repositorio para facilitar su revisión y verificación.
