# Deploying to one server

`docker-compose.prod.yml` runs the whole app on one Linux server, with HTTPS from Caddy. These steps use AWS Lightsail; any server with Docker, a public address and 2 GB of memory works the same way from step 3.

Use synthetic data only. Anyone who finds the site can register, and registration is not rate limited (see [known limitations](../super-path-fe/docs/known-limitations.md)).

## 1. Create the server

In Lightsail, create an Ubuntu instance with 2 GB of memory, then:

- Attach a static IP.
- In the firewall, open TCP ports 80 and 443 to everyone, and limit port 22 to your own IP address.
- Turn on automatic snapshots.

Set a spending alert in AWS Budgets.

## 2. Point a domain at it

Create a DNS `A` record from your domain to the static IP. Wait until `dig +short superpath.example.com` prints that IP: Caddy needs it to get a certificate. The site does not work without HTTPS, because the session cookies are `Secure`.

## 3. Prepare the server

Connect over SSH. The swap space keeps the Next.js build from running out of memory.

```bash
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker "$USER"
```

Sign out and in again, so that the `docker` group applies.

## 4. Start the app

```bash
git clone <repository address> super-path
cd super-path
cp .env.example .env
chmod 600 .env
nano .env
docker compose up -d --build --wait
```

In `.env`, set `DOMAIN` and give both secrets their own value from `openssl rand -hex 32`. Keep the `COMPOSE_FILE` line: without it, Compose starts the local demonstration with its insecure settings.

Open `https://<your domain>`, create an account, and upload `super-path-be/samples/synthetic-statement-2025-h2.pdf`.

## 5. Create an administrator

`seed_demo` and `seed_admins` refuse to run with the production settings. Create a superuser instead, then sign in to the web app to see the administration pages:

```bash
docker compose exec api python src/manage.py createsuperuser
```

The Django admin site is not published.

## 6. Schedule the cleanup

Run `crontab -e` and add a line that deletes expired sessions and sign-in attempts every day:

```text
0 3 * * * cd $HOME/super-path && docker compose exec -T api python src/manage.py flush_auth_state
```

## Update

```bash
git pull
docker compose exec -T postgres pg_dump -U superpath -Fc superpath > ~/superpath.dump
docker compose up -d --build --wait
docker image prune -f
```

Migrations run at every start. The site is briefly unavailable while containers are replaced.

## Restore the database

This replaces the current data with the backup. It does not include uploaded PDFs; the server's snapshots do.

```bash
docker compose stop api worker web
docker compose exec -T postgres pg_restore -U superpath -d superpath --clean --if-exists < ~/superpath.dump
docker compose up -d --wait
```

## Troubleshooting

- **Any container:** `docker compose ps -a` and `docker compose logs --tail 100 <service>`.
- **No certificate:** read `docker compose logs caddy`. Usually DNS does not point to the server yet, or port 80 or 443 is closed.
- **`set it in .env`:** a value in `.env` is empty.
- **Password authentication failed:** `POSTGRES_PASSWORD` was changed after the database was created. Put the old value back.

`docker compose down` stops the app and keeps its data. Adding `--volumes` deletes the data.
