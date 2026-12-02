FROM docker.io/apache/airflow:2.10.5-python3.11

ARG AIRFLOW_UID_BUILD=1000

ENV AIRFLOW_HOME=/opt/airflow
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

USER root

RUN usermod -u "${AIRFLOW_UID_BUILD}" airflow && \
    chown -R airflow:root /opt/airflow /home/airflow

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        openjdk-17-jdk-headless \
        wget \
        curl \
        procps \
        bash && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

ENV HADOOP_VERSION=3.5.0
ENV HADOOP_HOME=/opt/hadoop
ENV HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop

RUN wget -q "https://dlcdn.apache.org/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" -O /tmp/hadoop.tgz && \
    tar -xzf /tmp/hadoop.tgz -C /opt/ && \
    mv "/opt/hadoop-${HADOOP_VERSION}" "${HADOOP_HOME}" && \
    chown -R airflow:root "${HADOOP_HOME}" && \
    rm /tmp/hadoop.tgz

ENV PATH="${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin:${PATH}"

COPY requirements.txt /requirements.txt

USER airflow
RUN python3 -m venv /home/airflow/ol-venv && \
    /home/airflow/ol-venv/bin/pip install --no-cache-dir --upgrade pip && \
    /home/airflow/ol-venv/bin/pip install --no-cache-dir -r /requirements.txt

RUN python3 -m venv /home/airflow/pgvenv && \
    /home/airflow/pgvenv/bin/pip install --no-cache-dir --upgrade pip && \
    /home/airflow/pgvenv/bin/pip install --no-cache-dir pgserver && \
    ln -sfn /home/airflow/pgvenv /home/airflow/venv-pgtest

ENV OL_VENV=/home/airflow/ol-venv

WORKDIR /opt/airflow
