# DATA 789 Project 2: Real-Time Fraud Detection

The simulator publishes transactions to Kafka. The feature processor computes
rolling customer features and stores them in Redis. The FastAPI service uses
those features and a trained logistic regression model to score transactions.

## Setup and run

Prerequisites: Docker with Docker Compose and Python 3.12 with `venv`.
Run these commands from the repository root.

Tested environment: Ubuntu 24.04 LTS on Windows Subsystem for 
Linux (WSL), with Python 3.12, Docker Engine, and Docker Compose. 
The commands below assume a Bash shell.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python data/generate_seed.py
python -m src.models.train
docker compose up --build -d
```

The training step creates the model file that the Docker build copies into
the image. Once the API is healthy, check that the trained model loaded.

```bash
docker compose ps
curl -fsS http://localhost:8000/model/info
```

Expect `sklearn-logreg-v1`. Open the [API docs](http://localhost:8000/docs)
to try a prediction. The simulator exits after its configured run.

## Tests and benchmark

With the stack running and the virtual environment active:

```bash
python -m pytest -q tests/
python tests/test_performance.py --n 1000 --seed 789 --url http://localhost:8000
```

See the [saved benchmark results](evidence/performance-baseline.json).

## Blue-green demo

```bash
docker compose -f deployment/docker-compose.blue-green.yml up --build -d
curl -fsS http://localhost:8080/health
bash deployment/switch_traffic.sh
```

Run the switch script again to roll back. See the
[blue-green design and evidence](docs/blue_green_design.md).

## Stop both stacks

```bash
docker compose -f deployment/docker-compose.blue-green.yml stop
docker compose stop
```
