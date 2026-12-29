python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
sudo sed -i '/get-phonebook.sh/d' /etc/crontab   # kurt.py asks cashctrl by itself now
sudo cp -f kurt.service /lib/systemd/system/kurt.service
sudo chmod 644 /lib/systemd/system/kurt.service
sudo systemctl daemon-reload
sudo systemctl enable kurt.service
sudo systemctl restart kurt.service
