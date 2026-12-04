# robin-game

## Lancer avec Docker

Remplacer `PSEUDO` par le nom du compte Docker Hub.

### Linux (X11 ou XWayland, PulseAudio ou PipeWire)

```bash
docker run --rm \
  --user $(id -u):$(id -g) \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -e PULSE_SERVER=unix:/tmp/pulse \
  -v $XDG_RUNTIME_DIR/pulse/native:/tmp/pulse \
  PSEUDO/robin-game
```

Si l'affichage est refusé : `xhost +SI:localuser:$(id -un)`

### Windows 10/11 (Docker Desktop avec WSL2 et WSLg), dans PowerShell

```powershell
docker run --rm `
  -e DISPLAY=:0 `
  -v /run/desktop/mnt/host/wslg/.X11-unix:/tmp/.X11-unix `
  -v /run/desktop/mnt/host/wslg:/mnt/wslg `
  -e PULSE_SERVER=unix:/mnt/wslg/PulseServer `
  PSEUDO/robin-game
```

## Publier sur Docker Hub

```bash
docker login
docker build -t PSEUDO/robin-game:latest .
docker push PSEUDO/robin-game:latest
```

## Lancer sans Docker

```bash
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
python src/Main.py
```
