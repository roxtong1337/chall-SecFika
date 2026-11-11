# SecFika Web CTF — Tiga Challenge

Tiga challenge Web CTF yang **sengaja rentan** untuk laboratorium pribadi dan pembelajaran:

| No | Nama | Kategori | Level | Target lokal |
|---|---|---|---|---|
| 01 | ORBIT / DNS Diagnostics | Command Injection | Medium | http://127.0.0.1:8091 |
| 02 | PAPERTRAIL / Incident Viewer | LFI → RCE (log poisoning) | Medium–Hard | http://127.0.0.1:8092 |
| 03 | NIGHTDESK / Staff Access Portal | JWT Auth Bypass | Easy–Medium | Vercel (project terpisah) |

Format flag: `SecFika{...}`. NIGHTDESK dibuat khusus Vercel; dua challenge pertama memakai Docker. **Jangan bagikan folder `organizer/` dan source code ke peserta.**

## Syarat

- Windows + Docker Desktop dengan WSL integration aktif, atau Linux + Docker Engine dengan plugin Compose.
- Perintah `docker compose version` dan `docker info` berjalan normal.
- Dua port localhost bebas: 8091 dan 8092.

## Menjalankan

Di terminal dari folder proyek:

```bash
docker compose up -d --build
docker compose ps
```

Buka:

- `http://127.0.0.1:8091` — ORBIT
- `http://127.0.0.1:8092` — PAPERTRAIL

Stop dan hapus container beserta log ephemeral:

```bash
docker compose down
```

Restart bersih setelah sesi CTF:

```bash
docker compose down
docker compose up -d --force-recreate
```

## Deskripsi untuk peserta

Tersedia di `organizer/DESKRIPSI_PESERTA.md`; copy hanya deskripsi tanpa writeup dan flag.

## Pengaturan challenge

- ORBIT: ubah flag di `challenges/01-orbit-cmd/flag.txt`, lalu build ulang.
- PAPERTRAIL: ubah flag di `challenges/02-papertrail-lfi/getflag.c`, lalu build ulang.
- Rebuild: `docker compose up -d --build --force-recreate`.
- Hasil build terdiri dari dua container vulnerable dan gateway Nginx. Hanya gateway yang menerbitkan port host, dibatasi ke `127.0.0.1`.

## Isolasi

- Kedua challenge memakai jaringan Docker **internal terpisah** tanpa akses langsung ke internet.
- Aplikasi tidak dijalankan sebagai root, tidak privileged, tidak memiliki bind mount host, semua Linux capabilities di-drop.
- Filesystem container read-only; penyimpanan log challenge kedua hanya di tmpfs, sementara.
- Ada batas RAM, CPU, PID, dan timeout proses.
- Reverse proxy Nginx memiliki jaringan ingress normal dan dua jaringan internal, tetapi tidak menjalankan kode challenge.

**PERINGATAN:** Docker bukan batas keamanan yang cukup kuat terhadap seluruh jenis container escape. Paket ini memakai command execution nyata dan ditujukan untuk sesi lokal dengan peserta tepercaya. Jangan menerbitkannya ke internet dari laptop Windows/WSL pribadi melalui Tailscale Funnel. Untuk challenge publik, pindahkan ke VM/server disposable yang tidak memuat data pribadi serta tambah kontrol jaringan host dan mekanisme reset per peserta. Proyek ini BUKAN Docker Escape challenge.

## Kebutuhan RAM

Batas container: ORBIT 128 MiB, PAPERTRAIL 128 MiB, Nginx 64 MiB (total limit 320 MiB); mesin Docker/WSL tetap memerlukan RAM tambahan. Build image PHP mungkin memakai lebih banyak RAM sementara saat kompilasi. Gunakan `docker stats` untuk melihat pemakaian nyata.

## Troubleshooting

- `docker: command not found`: pasang Docker Desktop di Windows dan aktifkan Integrasi WSL (Settings → Resources → WSL Integration), atau gunakan Docker Engine Linux.
- `connection refused`: lihat `docker compose ps` dan `docker compose logs --tail=100`.
- Port bentrok: ubah sisi kiri `127.0.0.1:8091:8091` / `8092` di compose.
- Docker build memerlukan internet **untuk mengunduh image awal**. Isolasi jaringan berlaku saat container berjalan.
- Tes deployment yang berbahaya hanya di lab sendiri; jangan gunakan host/network sekolah tanpa izin.

## Dokumen penyelenggara

Buka `organizer/SOLUTIONS.md` hanya untuk panitia: detail vulnerability, reproduksi dengan curl, dan flag.

## NIGHTDESK di Vercel

Challenge ketiga berlokasi di `challenges/03-nightdesk-jwt/`. Saat impor repo ke Vercel, atur **Root Directory** menjadi path tersebut dan **Framework Preset** menjadi **Other**. Lihat README dalam folder challenge untuk cara deploy, environment variables, dan pengujian. Solusi panitia: `organizer/NIGHTDESK_SOLUTION.md` (jangan dibagikan).
