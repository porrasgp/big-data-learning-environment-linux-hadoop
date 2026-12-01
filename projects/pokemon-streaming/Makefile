.PHONY: up down logs-spark logs-producer battles alerts clean

COMPOSE = podman-compose --podman-args="--root $(HOME)/.local/share/containers/storage --runroot /run/user/1000/containers"

up:               ## Levanta todo (Zookeeper, Kafka, Spark y productor)
	$(COMPOSE) up --build -d

down:             ## Detiene los contenedores
	$(COMPOSE) down

clean:            ## Detiene y borra también los volúmenes (checkpoints, datos de Kafka)
	$(COMPOSE) down -v

logs-spark:       ## Ver los resultados que imprime Spark
	$(COMPOSE) logs -f spark-job

logs-producer:    ## Ver lo que emite el productor
	$(COMPOSE) logs -f producer

battles:          ## Leer el topic de batallas desde tu PC
	python scripts/consume.py pokemon.battles

alerts:           ## Leer el topic de alertas desde tu PC
	python scripts/consume.py pokemon.alerts --from-beginning
