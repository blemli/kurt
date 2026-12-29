# kurt

*the cashctrl contacts as a phonebook for the yealink*

## use

- the phonebook: http://kurt.local:8000/phonebook.xml (asks cashctrl every 30 minutes)
- ask cashctrl right now: http://kurt.local:8000/refresh

## install

`.env` next to `kurt.py`: `API_KEY`, `ORGANIZATION`, `LANGUAGE`. then `./install.sh`

## deploy

`git push`, then on the pi: `cd ~/kurt && git pull && sudo systemctl restart kurt`
