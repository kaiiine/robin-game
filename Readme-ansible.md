# Déploiement de l'appli 2048 sur Azure avec Ansible

Ce projet contient deux playbooks Ansible :

| Fichier | Rôle |
|---|---|
| `create_vm.yml` | Crée une VM Ubuntu 24.04 sur Azure (réseau, IP publique, NSG, VM) et génère `inventory.ini` avec l'IP de la VM |
| `deploy_app.yml` | Installe Nginx et Git sur la VM, récupère l'appli 2048 depuis GitHub et la publie sur le port 80 |
| `inventory.ini` | Inventaire Ansible (généré automatiquement par `create_vm.yml`) |

## Prérequis

- Linux ou WSL (Ubuntu) avec **Ansible** installé
- **Azure CLI** (`az`) et un abonnement Azure avec les droits de créer des ressources
- Une clé SSH dédiée à la VM
- La collection Ansible Azure et ses dépendances Python

### Installation des prérequis (Ubuntu / WSL)

```bash
# Ansible et pip
sudo apt install -y ansible python3-pip

# Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Collection Ansible pour Azure
ansible-galaxy collection install azure.azcollection

# Dépendances Python de la collection
# (on retire uamqp et azure-iot-hub, qui ne se compilent pas avec Python 3.14
#  et ne sont pas nécessaires pour créer une VM)
grep -viE "uamqp|azure-iot-hub" \
  /usr/lib/python3/dist-packages/ansible_collections/azure/azcollection/requirements.txt \
  > /tmp/req_azure.txt
pip install -r /tmp/req_azure.txt --break-system-packages
```

Si la collection est installée ailleurs, trouver son `requirements.txt` avec :

```bash
find / -name "requirements*.txt" -path "*azcollection*" 2>/dev/null
```

## Lancer le projet

Toutes les commandes se lancent depuis le dossier du projet, dans un terminal **Linux / Ubuntu (WSL)** et non dans PowerShell.

### 1. Générer la clé SSH (une seule fois)

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_vm2
```

Appuyer sur Entrée pour ne pas mettre de phrase secrète.

### 2. Se connecter à Azure

```bash
az login --use-device-code
az account show -o table
```

Ouvrir le lien affiché, saisir le code et se connecter avec son compte Azure. Vérifier que l'abonnement attendu est bien actif.

### 3. Adapter les variables de `create_vm.yml`

En haut du fichier, section `vars` :

| Variable | Valeur actuelle | À adapter si besoin |
|---|---|---|
| `resource_group` | `vm1_group` | Groupe de ressources existant sur lequel on a les droits |
| `location` | `austriaeast` | Région Azure disponible pour son abonnement |
| `vm_name` | `vm2` | Nom de la VM |
| `vm_size` | `Standard_B2ats_v2` | Taille de la VM |
| `admin_user` | `azureuser` | Utilisateur administrateur |

Le playbook ne crée pas de groupe de ressources : il doit déjà exister.

### 4. Créer la VM

```bash
ansible-playbook create_vm.yml
```

À la fin, `inventory.ini` contient l'IP publique de la VM et la commande de connexion SSH est affichée. Attendre 1 à 2 minutes que la VM démarre.

### 5. Tester la connexion

```bash
ssh -i ~/.ssh/id_vm2 azureuser@IP_DE_LA_VM   # répondre "yes", puis "exit"
ansible -i inventory.ini azure -m ping       # doit répondre "pong"
```

La première connexion SSH manuelle permet d'accepter l'empreinte de la VM, sans quoi Ansible refuse de se connecter.

### 6. Déployer l'application

```bash
ansible-playbook -i inventory.ini deploy_app.yml
```

Le récapitulatif doit afficher `failed=0`.

### 7. Vérifier

Ouvrir `http://IP_DE_LA_VM` dans un navigateur : le jeu 2048 s'affiche. L'IP est visible dans `inventory.ini`.

## Ce que fait chaque playbook

**create_vm.yml**
1. Crée le réseau virtuel et le sous-réseau
2. Crée l'IP publique (statique)
3. Crée le groupe de sécurité réseau (ports 22 et 80 ouverts)
4. Crée l'interface réseau
5. Crée la VM (Ubuntu 24.04, disque StandardSSD 30 Go, authentification par clé SSH)
6. Écrit `inventory.ini` avec l'IP de la VM

**deploy_app.yml**
1. Installe Nginx et Git
2. Clone l'appli depuis `https://github.com/gabrielecirulli/2048.git` dans `/var/www/2048`
3. Configure Nginx pour servir ce dossier sur le port 80
4. Désactive le site Nginx par défaut
5. Démarre Nginx et vérifie que la page répond

## Problèmes fréquents

| Symptôme | Cause et solution |
|---|---|
| `ansible-playbook` introuvable | On n'est pas dans le bon terminal. Ouvrir Ubuntu (WSL), pas PowerShell |
| `Failed to import the required Python library (azure)` | Dépendances Python manquantes : refaire l'étape d'installation des prérequis |
| `Failed to build wheel for uamqp` | Paquet non nécessaire : l'exclure du `requirements.txt` comme indiqué plus haut |
| `AuthorizationFailed` sur le groupe de ressources | Pas de droit pour créer un groupe : utiliser un groupe existant dans `resource_group` |
| `Host key verification failed` | Accepter l'empreinte avec un `ssh` manuel (étape 5) |
| `UNREACHABLE` | VM encore en démarrage, ou port 22 fermé dans le NSG |
| Échec de la tâche `git` | La branche du dépôt s'appelle peut-être `main` : changer `version: master` dans `deploy_app.yml` |
| `SkuNotAvailable` / `RequestDisallowedByPolicy` | Taille ou région non autorisée pour l'abonnement : changer `vm_size` ou `location` |

## Nettoyage

Pour éviter de consommer du crédit Azure, supprimer les ressources de la VM quand elles ne servent plus (par exemple depuis le portail Azure) ou désallouer la VM :

```bash
az vm deallocate -g vm1_group -n vm2
```

## Sécurité

- Ne jamais partager la clé privée `~/.ssh/id_vm2` (seule `id_vm2.pub` est publique).
- Ne pas écrire de mot de passe dans les fichiers du projet.