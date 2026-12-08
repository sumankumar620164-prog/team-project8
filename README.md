# Team Python Pipeline

A basic Python pipeline project.

## Requirements

- Python 3.11+
- Docker (optional)

## Setup

Create virtual environment:

python -m venv .venv

Activate environment (Windows):

.venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

## Run Pipeline

python app/pipeline.py

## Docker

Build:

docker build -t team-project9 .

Run:

docker run --rm team-project9