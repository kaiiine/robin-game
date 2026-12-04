# 1) Compilation du jeu pygame en WebAssembly avec pygbag
FROM python:3.12-slim AS build

RUN pip install --no-cache-dir pygbag==0.9.3 -r /dev/stdin <<REQ
pygame==2.6.1
pyscroll==2.31
PyTMX==3.32
REQ

WORKDIR /game
COPY main.py ./
COPY src/ src/
COPY map/ map/
COPY sprites/ sprites/
COPY sound/*.ogg sound/

# pytmx et pyscroll sont embarques avec le jeu
RUN SITE=$(python -c "import sysconfig; print(sysconfig.get_path('purelib'))") \
    && cp -r $SITE/pytmx $SITE/pyscroll src/ \
    && python -m pygbag --build --title "New Super Robin Bros" /game \
    && sed -i -E 's/(fb_ar *: *)1\.77/\11.3333/; s/(fb_width *: *)"1280"/\1"800"/; s/(fb_height *: *)"720"/\1"600"/; s/width="1280px"/width="800px"/; s/height="720px"/height="600px"/; s/width="1px"/width="800px"/; s/height="1px"/height="600px"/' build/web/index.html

# 2) Serveur web : uniquement des fichiers statiques
FROM nginx:alpine
# Accepte les gros cookies laisses par d'autres applications sur la meme adresse
RUN echo "large_client_header_buffers 4 64k;" > /etc/nginx/conf.d/headers.conf
COPY --from=build /game/build/web/ /usr/share/nginx/html/
EXPOSE 80
