#!/bin/bash

pip install --upgrade pip
pip install uvicorn fastapi

# Navigate to the agent directory
cd "$(dirname "$0")/../agent" || exit 1

uvicorn sync
