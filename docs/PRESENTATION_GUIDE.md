# Polar Science Portal — University Presentation Guide

> **A 10-Minute Step-by-Step Demonstration Script for Faculty Evaluation**  
> *Follow this exact sequence to deliver a polished, confident, and high-scoring presentation.*

---

## 🎯 Presentation Overview

- **Total Duration**: 10 Minutes (8 mins demo + 2 mins code walkthrough)
- **Primary Goal**: Demonstrate working functionality, explain the unique MongoDB integration, show clean modular code, and highlight the Arctic scientific outreach features.
- **Presenter Role**: Lead Full-Stack Django Developer.

---

## ⏱️ Minute-by-Minute Sequence

```text
[00:00 - 01:30] Introduction & Problem Statement
[01:30 - 03:30] Live Tour: Homepage, Global Search & Media Gallery
[03:30 - 06:00] Flagship Feature: Explore Topics & Arctic Research Portal
[06:00 - 07:30] Scientific Repository & Interactive Filtering
[07:30 - 08:45] Admin Control Center & CRUD Workflows
[08:45 - 10:00] Architecture, Code Walkthrough & Defense
```

---

### Phase 1: Introduction (00:00 – 01:30)

**What to say**:
> "Good morning/afternoon respected faculty members. Today I am presenting the **Polar Science Portal**, an integrated web application built with **Django 5**, **MongoDB**, and **Tailwind CSS**. 
> 
> The core problem we address is the fragmentation of polar climate data. Climate scientists and students lack a unified, visually engaging platform to explore Arctic and Antarctic research data, peer-reviewed publications, observational datasets, and high-latitude expedition media. 
> 
> A key technical highlight of this project is that it runs entirely on **MongoDB (PyMongo)** using the **Repository Pattern**—free from relational database constraints like SQLite or PostgreSQL—which allows flexible schema modeling for complex scientific metadata."

---

### Phase 2: Public Portal & UI Tour (01:30 – 03:30)

**What to demonstrate on screen**:
1. **Homepage (`/`)**:
   - Scroll down through the panoramic polar hero banner.
   - Point out the live telemetry metrics (indexed resources, active observatories, monitored disciplines).
   - Toggle **Dark Mode / Light Mode** in the navigation bar to demonstrate the **Aurora Nocturne** palette (midnight `#040914` background with glacial cyan accents).
2. **Global Search (`/search?q=ice`)**:
   - Type `ice` into the search bar.
   - Show how the cross-collection search queries articles, datasets, and news simultaneously in MongoDB.
3. **Media Archive (`/media-archive/`)**:
   - Show the grid of expedition photography, field audio, and drone videos.
   - Click format pills (*Photo*, *Video*, *Audio*) to demonstrate reactive filtering.

---

### Phase 3: Flagship Feature — Explore & Arctic Research (03:30 – 06:00)

**What to demonstrate on screen**:
1. **Topics Directory (`/explore/`)**:
   - Show the 8 polar research disciplines (Glaciology, Climate Science, Oceanography, etc.).
   - Demonstrate **Full-Card Clickability**: Click anywhere on the Arctic Research card to navigate directly to `/explore/arctic-research/`.
2. **Arctic Research Portal (`/explore/arctic-research/`)**:
   - **Climate Telemetry Strip**: Point out the live telemetry cards (*Sea Ice Minimum: 4.28 M km²*, *Greenland Mass Loss: –270 Gt/yr*, *Atmospheric CO₂: 424.8 ppm*, *Active Layer Thaw Depth: ~1.85 m*). Click on any card to show it opens corresponding repository records!
   - **Major Research Areas**: Highlight Sea Ice Studies, Permafrost, Polar Ecosystems, and Field Exploration.
   - **Featured Research with Filter Tabs**: 
     - Click **All** (28 resources).
     - Click **Datasets** (7 real datasets).
     - Click **Papers** (7 real peer-reviewed papers).
     - Click **Reports** (7 real ministerial reports).
     - Click **Field Guides** (7 real field safety manuals).
     - Show the instant client-side filtering and real data badges.
   - **Key Arctic Research Stations**: Show Ny-Ålesund (Svalbard), Summit Camp (Greenland), Toolik (Alaska), and CHARS (Canada).
   - **Circumpolar Observing Networks**: MOSAiC, CryoSat-2/ICESat-2, Ice-Tethered Profilers, and INTERACT.

---

### Phase 4: Scientific Repository (`/repository/`) (06:00 – 07:30)

**What to demonstrate on screen**:
1. **Repository List (`/repository/`)**:
   - Show real-world scientific datasets (CryoSat-2, Weddell Sea Bottom Water, Beaufort Gyre mooring records).
   - Filter by type using the dropdown/pills and demonstrate keyword search.
2. **Resource Detail View (`/repository/<id>/`)**:
   - Open a resource (e.g. *CryoSat-2 Pan-Arctic Sea Ice Thickness*).
   - Point out the DOI, author credits, file size, download format badges, and abstract.
   - Click the **Bookmark** button (requires user login or redirects smoothly).

---

### Phase 5: Admin Control Center (`/dashboard/`) (07:30 – 08:45)

**What to demonstrate on screen**:
1. Log in with admin credentials (`admin@polarscience.org` / `PolarAdmin2026!`).
2. Navigate to `/dashboard/`:
   - Point out the statistical summary cards (Total Resources, Published Articles, Media Files, Registered Users).
   - Show the recent content management table.
3. Open **Resource Management** (`/dashboard/resources/`):
   - Show the list of resources.
   - Open the **Create Resource** form to demonstrate validation and data entry.

---

### Phase 6: Code Walkthrough & Architecture Defense (08:45 – 10:00)

**Files to open in VS Code to impress the faculty**:

1. **Clean Project Structure (`apps/`)**:
   - Point to the clean Explorer: show how all 7 apps are organized in `apps/`.
   - Mention that `venv/`, `node_modules/`, and `__pycache__/` are hidden via `.vscode/settings.json` for professional presentation.

2. **`config/settings.py`**:
   - Show `sys.path.insert(0, str(BASE_DIR / 'apps'))`.
   - Show `INSTALLED_APPS` registering `apps.core`, `apps.accounts`, etc.
   - Show `DATABASES = {}` proving there is no relational database engine running.

3. **`database/repositories/base.py`**:
   - Show the `BaseRepository` class.
   - Explain how `find_by_id`, `insert`, `update_by_id`, and `count` abstract PyMongo collection calls.

4. **`apps/accounts/middleware.py`**:
   - Show `MongoSessionMiddleware`.
   - Explain: *"Django typically uses SQL tables for sessions. We implemented our own lightweight middleware that stores and verifies session tokens directly in MongoDB."*

5. **`apps/outreach/views.py`**:
   - Show the fallback resilience: if MongoDB is ever temporarily offline during an external review, the app gracefully serves rich fallback data without crashing.

---

## 💡 Quick Tips for High Marks
- **Speak confidently about MongoDB**: When asked why you didn't use PostgreSQL or SQLite, answer: *"Polar scientific data contains polymorphic metadata (DOIs for papers vs spatial bounding boxes and sensor models for datasets). MongoDB's document model avoids sparse tables and null columns."*
- **Highlight security**: Mention that passwords are never stored in plain text; they use Django's PBKDF2 with SHA-256 password hashing.
- **Mention accessibility**: Point out that all interactive cards have semantic `role="link"`, `tabindex="0"`, and keyboard navigation support (`Enter`/`Space`).
