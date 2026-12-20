#!/bin/bash

set -e

cd /home/albin/projects/marketplace-data-platform

source marketplaceenv/bin/activate

python run_pipeline.py