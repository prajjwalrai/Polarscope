# Polar Science Portal

> **Integrated Polar Research, Cryospheric Knowledge Repository & Scientific Outreach Platform**  
> Developed with **Django 5**, **MongoDB (PyMongo)**, and **Tailwind CSS**.

---

## 📌 Project Overview

The **Polar Science Portal** is an integrated scientific web platform designed for polar scientists, educators, academic researchers, and students. It centralizes verified Arctic and Antarctic research data, observational datasets, peer-reviewed publications, ministerial environmental reports, polar field expedition guides, and high-latitude photography/video archives.

Built specifically without relational database constraints, the portal utilizes a clean **NoSQL MongoDB** architecture, enabling flexible schema handling for complex scientific metadata, spatial coordinates, multi-author lists, and sensor telemetry.

---

## 🏗️ Clean Project Architecture

The project follows standard modern Django conventions with all business logic modularized into the `apps/` folder:

```text
DjangoProject/
├── apps/                               # Core business applications
│   ├── accounts/                       # Auth, sessions, profile, bookmarks
│   ├── core/                           # Homepage, About, global search, feedback
│   ├── dashboard/                      # Admin control center, user dashboard, CRUD
│   ├── media_gallery/                  # Polar photo/audio/video archive
│   ├── news/                           # Polar science news & announcements
│   ├── outreach/                       # Explore topics, Arctic & Antarctic portals
│   └── repository/                     # Datasets, papers, reports, field guides
├── config/                             # Django settings, root URLs, WSGI, ASGI
├── database/                           # MongoDB connection, repositories & seeds
│   ├── repositories/                   # Base, Content, Users, and Sessions
│   ├── connection.py                   # PyMongo client singleton
│   ├── indexes.py                      # MongoDB collection index definitions
│   └── seed.py                         # Initial database population script
├── templates/                          # Global HTML templates organized by app
├── static/                             # Frontend assets
│   ├── css/                            # Compiled output.css & specialized stylesheets
│   ├── js/                             # Global main.js interactions
│   ├── images/                         # Polar research photography & cards
│   └── src/                            # Tailwind CSS v4 input stylesheet
├── media/                              # Uploaded user files & avatars (MEDIA_ROOT)
├── docs/                               # Academic & presentation documentation
│   ├── PROJECT_EXPLANATION.md          # Architecture, modules & MongoDB guide
│   ├── PRESENTATION_GUIDE.md           # Step-by-step evaluation walkthrough
│   └── VIVA_QUESTIONS.md               # Anticipated viva questions & concise answers
├── manage.py                           # Django CLI entrypoint
├── requirements.txt                    # Python dependencies
├── package.json                        # Frontend build configuration
└── .env.example                        # Template environment variables
```

---

## 🛠️ Technology Stack

- **Backend Framework**: Django 5.x (Python 3.12+)
- **Database**: MongoDB (via `pymongo` and custom Repository Pattern)
- **Session & Auth**: Custom `MongoSessionMiddleware` (No SQL / No SQLite required)
- **Frontend Styling**: Tailwind CSS v4 (with custom "Aurora Borealis Nocturne" Dark Mode)
- **Icons**: Lucide Icons
- **Typography**: Source Serif 4 (headings), Inter (body), IBM Plex Mono (telemetry/data)

---

## 🚀 Key Modules & Capabilities

1. **Outreach & Exploration (`apps/outreach`)**:
   - `/explore/`: Interactive 8-domain grid covering Glaciology, Climate Science, Oceanography, Arctic/Antarctic ecosystems.
   - `/explore/arctic-research/`: Dedicated high-latitude portal with real-time vital sign telemetry (Sea ice minimum, Greenland mass balance, atmospheric CO₂, permafrost thaw depth), 4 major research areas, key research stations (Ny-Ålesund, Summit Camp, Toolik, CHARS), and circumpolar observing networks (MOSAiC, CryoSat-2, ITP, INTERACT).
   - **Interactive Filtering**: Real-time client-side filter tabs (*All*, *Datasets*, *Papers*, *Reports*, *Field Guides*).
   - **Full-Card Clickability**: Every card is fully navigable via mouse and keyboard (`Enter`/`Space`).

2. **Scientific Knowledge Repository (`apps/repository`)**:
   - `/repository/`: Curated archive of scientific resources with live full-text search, type filtering, and pagination.
   - `/repository/<id>/`: Detail view featuring DOI citations, author metadata, abstract, download format links, and one-click bookmarking.

3. **Expedition Media Gallery (`apps/media_gallery`)**:
   - `/media-archive/`: High-resolution photo galleries, audio field recordings, and drone footage with format filtering.

4. **Polar News & Bulletins (`apps/news`)**:
   - `/news/`: Research discoveries, expedition dispatches, and climate synthesis summaries.

5. **Admin Control Center & User Dashboard (`apps/dashboard`)**:
   - Overview metrics: resource counts, article activity, media assets, audit logs.
   - Complete CRUD management for scientific resources, articles, categories, and news items.

6. **Authentication & Session Management (`apps/accounts`)**:
   - Registration, secure PBKDF2 password hashing, login/logout, user profiles, and saved bookmarks.

---

## ⚙️ Quick Start & Local Setup

### 1. Prerequisites
- Python 3.10+ installed
- Node.js & npm (for Tailwind CLI)
- MongoDB Community Server running locally on `localhost:27017`

### 2. Environment Setup
```bash
# Clone the repository and enter the directory
cd DjangoProject

# Create and activate Python virtual environment
python -m venv venv
venv\Scripts\activate      # On Windows
# source venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure `.env`
Copy `.env.example` to `.env`:
```bash
copy .env.example .env
```
Ensure your MongoDB configuration matches your local instance:
```env
DJANGO_SECRET_KEY=dev-secret-key-polar-science-portal
DJANGO_DEBUG=True
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=polar_science_portal
```

### 4. Seed the Database
Populate initial polar categories, scientific articles, datasets, and the admin user:
```bash
python manage.py check
python database/seed.py
```

### 5. Build Frontend Assets (Optional if modifying CSS)
```bash
npm install
npm run css:build
```

### 6. Run the Development Server
```bash
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` in your browser.

---

## 🔑 Default Credentials

- **Admin User**: `admin@polarscience.org`
- **Password**: `PolarAdmin2026!`
- **Access**: Full access to Admin Control Center at `http://127.0.0.1:8000/dashboard/`

---

## 📚 Academic & Evaluation Documentation

For faculty presentations and viva preparation, refer to the dedicated guides in the `docs/` folder:
- [docs/PROJECT_EXPLANATION.md](docs/PROJECT_EXPLANATION.md): Deep-dive into architecture, MVT adaptation, and MongoDB repository pattern.
- [docs/PRESENTATION_GUIDE.md](docs/PRESENTATION_GUIDE.md): 10-minute presentation roadmap and demonstration flow.
- [docs/VIVA_QUESTIONS.md](docs/VIVA_QUESTIONS.md): 25+ anticipated viva questions with concise answers.
