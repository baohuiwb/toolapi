#!/bin/bash
ssh -F /dev/null -o StrictHostKeyChecking=no root@140.246.38.7 bash -s <<'EOS'
/opt/toolapi/venv/bin/python3 -c "import pytz; print('pytz', pytz.__file__)"
/opt/toolapi/venv/bin/python3 -c "import jsonschema; print('jsonschema ok')"
systemctl status toolapi-hub --no-pager | head -5
journalctl -u toolapi-hub -n 15 --no-pager
EOS
