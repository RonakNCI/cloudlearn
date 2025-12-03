#!/bin/bash
cd /var/app/current

mkdir -p /var/app/data
chown -R webapp:webapp /var/app/data
chmod 775 /var/app/data

sudo -u webapp /var/app/venv/*/bin/python3 manage.py migrate --noinput