# JARVIS Cloud

A small, private-first personal file cloud that can run on an Android phone with Termux. It provides a browser dashboard, password login, upload, download, and delete for files stored on the phone.

> **Important limitation:** this is a phone-hosted personal server, not a free GPU cloud or Windows PC. It cannot run Unreal Engine 5 on its own. It runs only while the phone and Termux process are available. Mobile networks commonly use carrier NAT, so remote access from outside your network needs a separately configured secure tunnel; do not expose the app directly to the public internet.

## Run on Android (Termux)

1. Install Termux from its official F-Droid or GitHub distribution.
2. Open Termux and run:

```bash
pkg update -y && pkg upgrade -y
pkg install python git -y
git clone https://github.com/ritakumarimotihari2020-bot/Jarvis-cloud-.git
cd Jarvis-cloud-
python -m pip install -r requirements.txt
cp .env.example .env
nano .env
```

3. In `.env`, set a private username and a long password (at least 16 characters), plus a random secret key. Do not share or commit this file.
4. Start the server:

```bash
chmod +x start.sh
./start.sh
```

5. Open `http://127.0.0.1:8080` in the phone's browser.

## Storage and safety

- Files are stored in `~/JARVIS-CLOUD-DATA` by default, outside the Git repository.
- The server binds to `127.0.0.1` by default, so it is only reachable from the same phone.
- Upload size is limited by `MAX_UPLOAD_MB` (default 100 MB).
- Login is required for file operations.
- Keep Android screen/battery settings in mind; Android may stop background processes.
- Back up important files separately. This is an early MVP, not enterprise-grade cloud storage.

## Configuration

See `.env.example`. For a remote connection, first configure a trusted HTTPS tunnel with access controls. Never change the bind address to `0.0.0.0` on an untrusted network.

## Roadmap

- [x] Private dashboard and login
- [x] Upload, download, delete
- [x] Phone-local storage
- [ ] Optional secure remote tunnel guide
- [ ] Encrypted backups and multi-device sync
- [ ] GPU compute integration (requires an actual GPU host)
