#!/usr/bin/env bash

sudo apt install pandoc
python3 -m pip install -r requirements.txt --upgrade
python3 -m pip install -r ../requirements.txt --upgrade
