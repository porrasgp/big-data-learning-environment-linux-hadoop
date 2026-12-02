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
        podman \
        uidmap \
        slirp4netns \
        fuse-overlayfs \
        curl \
        ca-certificates \
        procps \
        bash && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

USER airflow
RUN pip install --no-cache-dir podman-compose

WORKDIR /opt/airflow
