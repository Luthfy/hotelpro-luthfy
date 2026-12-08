# HotelPro

Aplikasi manajemen hotel berbasis **Odoo 18 Community** (Python 3.12). Modul
custom disimpan di folder `addons/`.

## Prasyarat

- [Docker](https://docs.docker.com/get-docker/) dan Docker Compose v2
  (sudah termasuk di Docker Desktop)
- Port `8069` belum dipakai aplikasi lain

## Menjalankan aplikasi

1. Jalankan container (Odoo + PostgreSQL) di latar belakang:

   ```bash
   docker compose up -d
   ```

2. Buka <http://localhost:8069> di browser.

3. Saat pertama kali dibuka, Odoo menampilkan halaman pembuatan database.
   Isi nama database, email dan password admin, bahasa (mis. Indonesian),
   dan negara, lalu klik **Create database**.

4. Setelah masuk, aktifkan **Developer Mode** (Settings → Activate the
   developer mode) agar menu **Apps → Update Apps List** tersedia untuk
   memuat modul dari folder `addons/`.

### Layanan

| Layanan | Image         | Keterangan                                           |
|---------|---------------|------------------------------------------------------|
| `odoo`  | `odoo:18.0`   | Web Odoo di port `8069`; `./addons` → `/mnt/extra-addons` |
| `db`    | `postgres:16` | Database; user/password `odoo` / `odoo`              |

Data database dan filestore Odoo disimpan di volume Docker `db-data` dan
`odoo-data`, jadi tetap ada walau container dihentikan.

## Perintah sehari-hari

Melihat log Odoo:

```bash
docker compose logs -f odoo
```

Restart Odoo (perlu setelah mengubah file Python di modul):

```bash
docker compose restart odoo
```

Install atau upgrade modul dari command line (ganti `nama_db` dan
`nama_modul`):

```bash
docker compose exec odoo odoo -d nama_db -u nama_modul --stop-after-init --db_host=db --db_user=odoo --db_password=odoo
```

Menjalankan test sebuah modul (test ada di `addons/<modul>/tests/`):

```bash
docker compose exec odoo odoo -d nama_db -u nama_modul --test-enable --stop-after-init --db_host=db --db_user=odoo --db_password=odoo
```

Menghentikan aplikasi:

```bash
docker compose down
```

Menghentikan **dan menghapus semua data** (database + filestore):

```bash
docker compose down -v
```

## Struktur folder

```
hotelpro/
├── addons/              # modul Odoo custom HotelPro
├── docker-compose.yml   # konfigurasi Odoo + PostgreSQL
└── CLAUDE.md            # aturan pengembangan project
```

## Aturan pengembangan

Lihat [CLAUDE.md](CLAUDE.md) untuk konvensi project (bahasa label, penggunaan
field Monetary, kewajiban test, dan larangan mengubah modul bawaan Odoo).
