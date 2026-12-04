# robin-game

Jeu pygame jouable dans le navigateur (compilé en WebAssembly avec
[pygbag](https://pygame-web.github.io/)). Commandes : flèches ou ZQSD pour se déplacer, flèche du haut, Z ou Espace pour sauter
(appui bref : petit saut, appui long : grand saut). Maj pour courir.
Bouton « Menu » ou Échap : pause, reprendre ou revenir à l'accueil.

## Tester en local

```bash
docker compose up --build -d
```

Puis ouvrir <http://127.0.0.1:8000>. Utiliser `127.0.0.1` et non `localhost` :
avec `localhost`, pygbag passe en mode développement et le jeu ne se charge pas.

## Mettre en ligne sur un VPS

Sur le PC (remplacer `kaiine` si le compte Docker Hub change) :

```bash
docker compose build
docker compose push
```

Sur le VPS, copier `docker-compose.yaml`, puis :

```bash
docker compose pull
docker compose up -d --no-build
```

Le jeu est alors sur `http://IP_DU_VPS:8000`. Pour un nom de domaine en HTTPS,
placer un reverse proxy (Caddy, Nginx, Traefik) devant le port 8000.

Le navigateur des joueurs télécharge le moteur Python depuis
`pygame-web.github.io` : il faut donc un accès à internet.

## Lancer sur le PC sans navigateur

```bash
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
