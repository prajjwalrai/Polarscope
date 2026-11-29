# Polar Science Portal — Project Explanation

> **A Comprehensive Guide to Architecture, Design Patterns, and Implementation**  
> *Prepared for University Project Presentation and Technical Defense*

---

## 1. Executive Summary & Problem Statement

### 1.1 Motivation
Polar regions (the Arctic and Antarctic) are the primary drivers of global climate regulation, sea level dynamics, and atmospheric circulation. However, polar scientific research is fragmented across dispersed observatories, non-standardized repositories, and isolated research agencies.

### 1.2 Solution
The **Polar Science Portal** bridges this gap by unifying:
1. **Scientific Outreach**: Educating students, researchers, and the public on 8 major polar research disciplines.
2. **Knowledge Repository**: Providing search, categorization, and download metadata for peer-reviewed papers, CryoSat/MOSAiC datasets, ministerial reports, and field safety protocols.
3. **Expedition Media Gallery**: High-latitude imagery, sensor videos, and field audio recordings.
4. **Admin Control Center**: A centralized management dashboard for content curators.

---

## 2. High-Level Architecture: Django MVT + NoSQL MongoDB

Traditional Django projects rely on Django's ORM mapped to a relational database (PostgreSQL/SQLite). The **Polar Science Portal** was specifically architected with **MongoDB** via **PyMongo** using the **Repository Pattern**.

```mermaid
flowchart TD
    User([Client / Browser]) <--> |HTTP Requests| NGINX[Django Web Server]
    NGINX <--> |Routing & Middleware| URLConf[config/urls.py]
    URLConf <--> |Dispatches| Views[apps/*/views.py]
    
    subgraph Data Layer
        Views <--> |CRUD Calls| Repos[database/repositories/*]
        Repos <--> |PyMongo Driver| DB[(MongoDB: polar_science_portal)]
    end
    
    subgraph Presentation Layer
        Views <--> |Context Dict| Templates[templates/*]
        Templates <--> |Compiled CSS/JS| Static[static/output.css & static/images]
    end
```

### 2.1 Why MongoDB for Scientific Data?
- **Schema Flexibility**: A scientific dataset has attributes like `geographic_bounds`, `sensor_models`, and `sampling_rate`, whereas a research paper has `doi`, `journal`, and `abstract`. MongoDB handles polymorphic documents natively without sparse relational tables.
- **Fast Text & Geospatial Indexing**: Efficient JSON-like document querying.
- **High-Performance Document Reads**: Fast retrieval of nested author lists and telemetry metadata in a single read query.

---

## 3. Database Layer & The Repository Pattern

Instead of embedding raw PyMongo queries directly inside views, the portal encapsulates all data access within `database/repositories/`:

### 3.1 `database/connection.py`
- Implements a singleton database connection.
- Uses `MONGO_URI` and `MONGO_DB_NAME` from `.env`.
- Provides connection pooling and timeout handling so that if MongoDB is temporarily down, the application degrades gracefully using cached fallbacks.

### 3.2 `database/repositories/base.py` (`BaseRepository`)
The abstract base class providing common data operations:
- `find_by_id(doc_id)`: Converts string to `ObjectId` and fetches a document.
- `find_many(query, sort, skip, limit)`: Paginated and sorted querying.
- `insert(data)`: Timestamps and saves documents with auto-generated `_id`.
- `update_by_id(doc_id, data)`: Modifies existing documents.
- `delete_by_id(doc_id)`: Deletes a document.
- `count(query)`: Counts matching records.

### 3.3 Domain Repositories (`database/repositories/`)
- **`UserRepository`**: Handles user accounts, PBKDF2 password verification via `django.contrib.auth.hashers`, roles (`admin` vs `user`), and profile updates.
- **`SessionRepository`**: Backs the custom `MongoSessionMiddleware`, saving sessions directly to MongoDB without relational session tables.
- **`ResourceRepository`**: Handles datasets, papers, reports, and field guides with type filtering and full-text keyword search.
- **`ArticleRepository`**: Manages science outreach articles.
- **`MediaAssetRepository`**: Photo, video, and audio assets.
- **`CategoryRepository`**: The 8 polar research disciplines.
- **`BookmarkRepository`**: Manages user-saved research resources.

---

## 4. Detailed Module Walkthrough (`apps/`)

### 4.1 `apps/accounts/` (Authentication & Security)
- **`MongoSessionMiddleware`**: Intercepts requests, reads the `polar_session` cookie, verifies the session token against MongoDB, and attaches `request.current_user`.
- **`decorators.py`**: `@login_required` and `@admin_required` enforce view-level permissions.
- **`views.py`**: Handles `login`, `register`, `logout`, profile editing, and user bookmark management.

### 4.2 `apps/core/` (Public Landing & Global Search)
- **`homepage`**: Displays panoramic polar hero video/banner, live platform metrics, and recent publications.
- **`about`**: Explains the portal's scientific mission and international polar research collaborators.
- **`global_search`**: Cross-collection search querying articles, repository items, and news simultaneously.
- **`context_processors.py`**: Injects user session info and site metadata globally into all templates.

### 4.3 `apps/outreach/` (Polar Research Exploration)
- **`explore_index`**: Visual directory of the 8 polar research topics with cards linking directly to detail pages.
- **`arctic_research`**: Specialized portal featuring:
  - Real-time scientific telemetry strip (Sea Ice minimum, Greenland mass loss, atmospheric CO₂, active layer thaw).
  - 4 major research areas (Sea ice, Permafrost, Ecosystems, Fieldwork).
  - **Featured Research with Client-Side Filter Tabs**: Filter instantly between Datasets, Papers, Reports, and Field Guides.
  - Key high-latitude research stations (Ny-Ålesund, Summit Camp, Toolik, CHARS).
  - Circumpolar observing networks (MOSAiC, CryoSat-2, ITP, INTERACT).
- **`topic_detail`**: Dynamic landing page for any of the other 7 polar topics.

### 4.4 `apps/repository/` (Scientific Archive)
- **`repository_list`**: Paginated catalog of scientific resources with search query filters and type pills.
- **`resource_detail`**: Deep metadata page featuring DOI, authors, download formats, abstract, and bookmarking.

### 4.5 `apps/dashboard/` (Administrative Control Center)
- Available exclusively to authenticated administrators (`role: admin`).
- Live system analytics: total resources, articles published, media files, and registered users.
- Full CRUD interfaces for creating, editing, and deleting repository resources, news articles, and media items.

### 4.6 `apps/media_gallery/` & `apps/news/`
- **`media_gallery`**: Dedicated photo/audio/video viewer with modal playback and format filtering.
- **`news`**: Polar environmental bulletins and science expedition dispatches.

---

## 5. Frontend & UI Engineering

### 5.1 Tailwind CSS v4 Engine
The project utilizes Tailwind CSS v4 CLI (`@tailwindcss/cli`), compiling from `static/src/css/input.css` to `static/css/output.css`.

### 5.2 Aurora Borealis Nocturne (Unique Dark Mode)
Unlike generic dark modes that use flat charcoal `#121212`, the portal features a custom dark mode palette inspired by Arctic polar nights:
- Background: Oceanic Midnight (`#040914`)
- Card Surfaces: Deep Arctic Navy (`#08162b`)
- Accents: Glacial Cyan (`#00d8f6`) and Aurora Emerald (`#10b981`)
- Anti-FOUC (Flash of Unstyled Content): A lightweight vanilla JS snippet in `base.html` evaluates `localStorage` before the DOM renders, preventing screen flash.

---

## 6. Key Design Patterns Implemented
1. **Repository Pattern**: Clean decoupling of business logic from database operations.
2. **Model-View-Template (MVT)**: Django's standard architectural pattern adapted for document databases.
3. **Singleton Pattern**: Ensures a single persistent MongoDB client instance across requests.
4. **Middleware Pattern**: Custom session resolution and authentication pipeline.
