#!/bin/bash
# Ouvre le workflow dans l'interface Orange (Orange3 3.41 + add-on Explain, venv ../../.venv-orange)
cd "$(dirname "$0")/.."
/Users/alaethelegend/Desktop/TP/.venv-orange/bin/python -m Orange.canvas orange/workflow_remboursement.ows
