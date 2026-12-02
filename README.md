# 🚀 Big-data-learning-environment-linux-hadoop

Repositorio para instalación y configuración de:

- 🖥️ VirtualBox
- 🐧 Ubuntu
- 🐘 Hadoop
- 🐝 Hive
- ⚡ Spark

Además incluye:

- 🤖 scripts de automatización
- 📊 proyectos de Big Data
- 📓 notebooks
- 🗂️ datasets
- 📚 documentación técnica

---

# 🏗️ Arquitectura

🧩 Single Node Hadoop Cluster

---

# ⚙️ Instalación del entorno

El stack (Java, Hadoop/HDFS, Spark, Hive, PostgreSQL y Airflow) se instala y
configura desde el repositorio hermano
[`bigdata-installer`](projects/bigdata-installer/):

```bash
cd projects/bigdata-installer
./install.sh
source projects/bigdata-installer/tools/env.sh
```

Este repositorio queda para los proyectos, los manuales y las prácticas.

---

# 🛠️ Tecnologías

- 🐘 Hadoop 3.5.0
- 🐝 Hive 4.0.1
- ⚡ Spark 3.5.5
- 🐧 Ubuntu
- ☕ Java 17 (Java 11 solo para el Hive real)

---

# 🎯 Objetivos del Proyecto

- 📦 Aprender ecosistemas Big Data
- ⚙️ Automatizar instalaciones
- 🧪 Realizar pruebas locales
- 📈 Desarrollar proyectos de Data Engineering
- 🔍 Experimentar con procesamiento distribuido

---

# 📂 Contenido del Repositorio

```text
setup/        -> Instalaciones y configuraciones
docs/         -> Manuales y documentación
projects/     -> Proyectos independientes
