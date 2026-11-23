Helperr runs as one Docker container. These steps use Unraid's Docker tab, but any Docker host works the same way.

## The image

`ghcr.io/ryanthornburg/plex-library-helperr`, with these tags:

| Tag | What you get |
| --- | --- |
| `latest` | The newest release. Use this one. |
| `2` | The newest 2.x release. It never jumps to a 3.0 that needs you to change something. |
| `2.8.0` | That exact release, if you'd rather update by hand. |
| `edge` | Every push to `mainline`, before it's released. |
| `sha-<commit>` | One exact build, to pin or roll back to. |

What changed in each release is in the [CHANGELOG](https://github.com/RyanThornburg/plex-library-helperr/blob/mainline/CHANGELOG.md) and on the releases page. The version you're running is at the bottom of the sidebar.

## Add the container

| Field | Value |
| --- | --- |
| Name | `plex-library-helperr` |
| Repository | `ghcr.io/ryanthornburg/plex-library-helperr:latest` |
| Network Type | The custom Docker network your *arr containers are on |
| Extra Parameters | `--read-only --cap-drop ALL --security-opt no-new-privileges` |
| Post Arguments | `--serve` |
| Path | `/config` → `/mnt/user/appdata/plex-library-helperr/config` |
| Port | Container port `8080` to a free host port, e.g. `8780` (password sign-in only) |
| Variable `HELPERR_SECRET_KEY` | 32 or more random characters, e.g. from `openssl rand -hex 32`. Mark it masked. |
| Variable `REMOVERS_ALLOW_APPLY` | `true` to allow removers and duplicate versions to delete anything. Leave it out until you trust your rules. |

A few things worth knowing:

- **`HELPERR_SECRET_KEY`** encrypts the API keys you enter in the app. Keep a copy somewhere safe. Without it you'd have to enter every key again.
- **`/config`** holds the database (`helperr.db`) and logs. Put it on a cache pool, not the array: SQLite and Unraid's FUSE layer don't get along. If the container can't write there, `chown 99:100` the folder.
- **Service addresses** can't use `localhost`, which inside the container is the container itself. Use the server's IP, or the container name (e.g. `http://sonarr:8989`) when Helperr is on the same Docker network.

## Sign in

The app always needs a sign-in, and won't start unless the one you picked is fully set up. Pick one with `AUTH_MODE`.

### With a password (the default)

1. Start the container and open its log (the log icon on the Docker tab). Look for a line like:

    ```text
    WEB  No password is set yet. Open the app and enter this setup token to create the login: abc123...
    ```

2. Open `http://<server>:8780` and enter the setup token, a username and a password (12 characters or more).

The token means only someone who can read the server's logs can create the login. Restarting before then writes a new one.

![Sign-in page](images/login.png)

After that:

- Change the password under **Settings → Login**, where you can also sign out every other browser.
- Five wrong passwords within 15 minutes lock sign-in until the first of them is 15 minutes old, so 15 minutes at most. The sign-in page says how long is left, and restarting the container clears it.
- Browsers stay signed in for 30 days after you last used them, 90 days at most.
- To use it away from home, put it behind a reverse proxy with HTTPS (Nginx Proxy Manager, SWAG, Traefik, a Cloudflare Tunnel) instead of opening the port on your router. When the proxy says the connection is HTTPS (the `X-Forwarded-Proto` header, which those all send), the sign-in cookie is marked HTTPS only.
- Behind a proxy, the five-wrong-passwords lock counts everyone coming through it together, but browsers already signed in carry on.

**Forgot the password?** Run this on the server (or `python main.py --reset-login` in the container's Console):

```bash
docker exec plex-library-helperr python main.py --reset-login
```

It deletes the login, signs every browser out and prints a new setup token. Your settings and history aren't touched. There's no reset on the web page on purpose.

### With Cloudflare Access

If you already use Cloudflare Zero Trust, Access can do the sign-in. The container then publishes **no port**: Cloudflare reaches it through a tunnel.

1. **Tunnel:** Zero Trust → Networks → Tunnels → Create a tunnel (Cloudflared). Pick Docker and copy the token.
2. **cloudflared container**: repository `cloudflare/cloudflared:<version>` (pin one), the same network as Helperr, Post Arguments `tunnel --no-autoupdate run`, variable `TUNNEL_TOKEN` = the token.
3. **Public hostname** on the tunnel, e.g. `helperr.example.com`, pointing at `http://plex-library-helperr:8080`.
4. **Access application:** Zero Trust → Access → Applications → Add → Self-hosted, for that hostname, with an Allow policy for only your email. Copy its **Audience (AUD) tag**.
5. On the Helperr container, remove the port and add:

    | Variable | Value |
    | --- | --- |
    | `AUTH_MODE` | `cloudflare` |
    | `CF_ACCESS_TEAM_DOMAIN` | `<team>.cloudflareaccess.com` |
    | `CF_ACCESS_AUD` | The AUD tag |
    | `ALLOWED_EMAILS` | Your Access email (comma separated for more than one) |

Helperr checks every request for a valid Access token and an allowed email, so even someone on your network can't get in around Cloudflare.

## Updating

Pull the new image (Unraid: Check for Updates, or CA Auto Update). Database changes run by themselves at startup. A new major version (3.0) is the only kind that needs you to do something, and its changelog says what.

### From version 1

Version 1 was a command line script that read `config.toml`. Version 2 doesn't read it: settings live in the app's database and are edited on the Settings pages. Set up the web app as above, then enter your connections and rules in the app ([[Getting Started]], [[Settings Reference]] for the names you knew from `config.toml`). The command line jobs still work, reading the same database (see [[Command Line]]).

Version 1 isn't maintained anymore. If you need it, its last commit is tagged `v1` and its image is `ghcr.io/ryanthornburg/plex-library-helperr:sha-b421917`.

Next: [[Getting Started]].
