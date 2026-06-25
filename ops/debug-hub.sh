#!/bin/bash
ssh -F /dev/null -o StrictHostKeyChecking=no root@140.246.38.7 'cd /opt/toolapi && SITE=hub DOMAIN=toolapi.org /opt/toolapi/venv/bin/python3 -c "import main; print(main.SERVER_VERSION)" 2>&1 | tail -5'
