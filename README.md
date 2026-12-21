# Adpat Explore

![schema d'architecture de l'application](https://github.com/dataforgoodfr/adapt-explore/blob/main/docs/project_schema.png?raw=true)

## ETL

Dans le dossier `./backend`, un projet en python

## Application

Dans le dossier `./frontend`, un projet en NextJS

## Application administration

Nous utilisont [NocoDB](https://docs.nocodb.com/) comme application d'administration. NocoDB est démarré via `compose.yml`

Une fois démarrée l'application est disponible sur `http://localhost:8080`.

Au démarrage de NocoDB, l'utilisateur super admin est créé automatiquement (via `NC_ADMIN_EMAIL` / `NC_ADMIN_PASSWORD`, voir `.env`).

Une fois l'infrastructure démarrée, créer l'intégration de la base de données `adapt_explore` (connexion `db:5432`, schéma `public`) avec le script prévu à cet effet :

```
# depuis le dossier ./database
uv run --env-file ../.env scripts/init_integration_nocodb.py
```

Il ne reste ensuite plus qu'à ajouter cette intégration comme source de donnée dans l'interface NocoDB.

## Variables d'environnement

Copier le fichier `.env.example` et créer un fichier `.env`

```
cp .env.example .env
```

## Démarrer l'infrascruture

```
podman compose up -d
# OU
docker compose up -d
```

## Databases

L'application utilise deux databases :

- `administration` pour l'applciation NocoDB
- `adapt_explore` pour les données métier

Ces databases sont créées lors du démarrage de l'infrastructure

- `administration` par la variable `POSTGRES_DB`
- `adapt_explore` par le script `database/postgres-init/create-databases.sql` utilisé par le container de Postgres.

### Migration de schema

Les migrations de schema sont gérer par [yoyo-migrations](https://ollycope.com/software/yoyo/latest/#).

Dans le dossier `./database`, si c'est le premier lancement installez les dépendances

```
uv sync
```

Vérifier que la base de données est démarrée (cf. Démarrer l'infrascruture) et jouer les migrations

```
uv run --env-file ../.env yoyo apply
# ou avec le batch_mode pour approuver automatiquement l'application.
uv run --env-file ../.env yoyo -b apply 
```

Pour ajouter un nouveau fichier de migration

```
uv run --env-file ../.env yoyo new --sql -m "..."
```

### Remplir la base de donnée

Vous pouvez remplir la base de donnée avec données aléatoires, cela peut-être utile pendant les développements frontend

```
# Depuis le dossier ./frontend
# Remplir la database 
npm run db:seed -- --up

# Truncate la database
npm run db:seed -- --down
```

### Mettre à jour les schemas Drizzle

Quand le schema de la base de donnée évolue il peut-être necessaire de mettre à jour les schemas Drizzle pour synchroniser les deux.

```
# Depuis le dossier ./frontend
npm run db:introspect
```

## Frontend

### Démarrer l'application frontend

```
# Depuis le dossier ./frontend
npm run dev
```
