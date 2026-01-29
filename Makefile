# Makefile for managing python packages and dependencies

VENV = venv
PYTHON = $(VENV)/bin/python3
PIP = $(VENV)/bin/pip

.PHONY: help venv install freeze dev clean

help:
	@echo "Available commands:"
	@echo "  make venv        - Create a virtual environment"
	@echo "  make install     - Install dependencies from requirements.txt"
	@echo "  make freeze      - Update requirements.txt from current environment"
	@echo "  make dev         - Run the FastAPI development server"
	@echo "  make clean       - Remove virtual environment and cached files"

venv:
	@echo "Creating virtual environment..."
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip

install: venv
	@if [ -f requirements.txt ]; then \
		echo "Installing packages from requirements.txt..."; \
		$(PIP) install -r requirements.txt; \
	else \
		echo "requirements.txt not found. Please create it first."; \
	fi

freeze:
	@echo "Freezing dependencies to requirements.txt..."
	$(PIP) freeze > requirements.txt

dev:
	@echo "Starting FastAPI development server on port 8001 (SSL Bypass Active)..."
	PYTHONHTTPSVERIFY=0 CURL_CA_BUNDLE="" HTTPX_VERIFY=0 SSL_CERT_FILE="" $(PYTHON) -m uvicorn app.main:app --reload --port 8001

clean:
	@echo "Cleaning up..."
	rm -rf $(VENV)
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
