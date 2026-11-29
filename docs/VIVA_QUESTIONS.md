# Polar Science Portal — Project Viva Questions & Answers

> **Essential Technical Defense Questions for University Evaluation**  
> *Clear, concise, and easy-to-remember answers based on your actual code implementation.*

---

## 🏛️ Section 1: Django & Architecture

### Q1: What architectural pattern does Django follow?
**Answer**: Django follows the **MVT (Model-View-Template)** pattern:
- **Model**: Data access and schema layer (in our project, encapsulated by our PyMongo Repositories).
- **View**: Business logic handler that accepts HTTP requests and returns HTTP responses or renders templates.
- **Template**: HTML presentation layer containing Django template tags (`{% if %}`, `{% for %}`, `{{ variable }}`).

### Q2: Why did you group your apps inside an `apps/` directory?
**Answer**: Grouping business apps inside `apps/` follows modern production Django standards. It prevents root-level clutter, keeps configuration separate from application logic, and improves project modularity and maintainability.

### Q3: How did you configure Django to recognize apps inside `apps/`?
**Answer**: 
1. We added `sys.path.insert(0, str(BASE_DIR / 'apps'))` in `config/settings.py` and `manage.py`.
2. Registered each app in `INSTALLED_APPS` as `'apps.<app_name>'` (e.g. `'apps.accounts'`).
3. Set `name = 'apps.<app_name>'` and `label = '<app_name>'` in each app's `AppConfig` to preserve URL namespace resolution.

### Q4: What is the purpose of `config/urls.py`?
**Answer**: It is the **Root URLConf**. It uses `django.urls.include()` to delegate sub-path URL routing to each individual application's `urls.py`.

---

## 🍃 Section 2: MongoDB & PyMongo Integration

### Q5: Why did you choose MongoDB instead of SQLite or PostgreSQL?
**Answer**: Scientific polar records are **polymorphic**:
- Research papers have fields like `doi`, `journal`, `issn`, and `citation`.
- Observational datasets have fields like `geographic_coordinates`, `sensor_model`, and `sampling_frequency`.
- Relational tables would require many nullable columns or complex join tables. MongoDB stores these naturally as JSON-like documents.

### Q6: How does Django connect to MongoDB if there is no `DATABASES` entry in `settings.py`?
**Answer**: We set `DATABASES = {}` and connect natively via **PyMongo** using a singleton database client implemented in `database/connection.py`.

### Q7: What is the Repository Pattern and why did you use it?
**Answer**: The Repository Pattern mediates between the data access layer and the business logic layer. In our project:
- `BaseRepository` in `database/repositories/base.py` provides common CRUD methods (`find_by_id`, `insert`, `update_by_id`, `delete_by_id`, `count`).
- Domain repositories like `ResourceRepository` and `UserRepository` inherit from `BaseRepository`, so views never write raw database queries directly.

### Q8: How are MongoDB `_id` ObjectIds handled in Django views?
**Answer**: MongoDB assigns a 24-character hexadecimal `ObjectId` as primary key. When querying, we convert strings from the URL into `ObjectId` using `database.repositories.base.to_object_id()`. In templates, we serialize `_id` into a string.

### Q9: What happens if MongoDB is temporarily unavailable or down?
**Answer**: Our views implement graceful degradation: database calls are wrapped in `try...except` blocks that log a warning and fall back to curated static datasets (`REAL_ARCTIC_RESOURCES`), ensuring the portal never crashes with an unhandled 500 error.

---

## 🔐 Section 3: Authentication, Sessions & Security

### Q10: How does user authentication work without Django's default SQL User model?
**Answer**: We built custom authentication in `apps/accounts/`:
- User credentials and roles (`admin`, `user`) are stored in MongoDB's `users` collection.
- Passwords are encrypted using Django's secure `make_password()` (PBKDF2 with SHA-256) and verified using `check_password()`.

### Q11: How are user sessions maintained without a relational session table?
**Answer**: Through our custom `MongoSessionMiddleware` in `apps/accounts/middleware.py`. It inspects the `polar_session` HTTP cookie, queries the `sessions` collection in MongoDB, and attaches the authenticated user object to `request.current_user`.

### Q12: How do you restrict access to admin views?
**Answer**: We use custom Python decorators in `apps/accounts/decorators.py`:
- `@login_required`: Redirects unauthenticated visitors to `/accounts/login/`.
- `@admin_required`: Ensures `request.current_user.get('role') == 'admin'`.

### Q13: What security protections are enabled in the portal?
**Answer**:
1. **CSRF Protection**: `CsrfViewMiddleware` protects all POST forms with secure tokens.
2. **XSS Protection**: Django template engine auto-escapes HTML characters.
3. **HTTP-Only Cookies**: The `polar_session` cookie is marked `HttpOnly` and `SameSite='Lax'` to prevent JavaScript theft.
4. **Environment Isolation**: Secret keys and database credentials are stored in `.env` and excluded via `.gitignore`.

---

## 🎨 Section 4: Frontend, Styling & UI Features

### Q14: How does Tailwind CSS work in this project?
**Answer**: We use **Tailwind CSS v4 CLI** (`@tailwindcss/cli`). The base directives, custom color variables, and components reside in `static/src/css/input.css`, and compile into the optimized stylesheet `static/css/output.css`.

### Q15: What is "Anti-FOUC" and how did you prevent screen flashing in dark mode?
**Answer**: FOUC stands for **Flash of Unstyled Content**. To prevent it, `base.html` runs a small inline JavaScript script in the `<head>` before the DOM renders. It reads `localStorage.getItem('theme')` and immediately applies the `.dark` class to `<html>`, avoiding any visual flickering.

### Q16: How is the client-side resource filtering implemented on the Arctic Research page?
**Answer**: In `apps/outreach/templates/outreach/arctic_research.html`, the filter buttons (*All*, *Datasets*, *Papers*, *Reports*, *Field Guides*) have event listeners that read the `data-type` attribute on each `.arctic-res-card` and toggle `style.display = 'flex'` or `'none'` instantly without reloading the page.

### Q17: What makes all the cards accessible on the Explore and Repository pages?
**Answer**: Every card container has:
1. `cursor-pointer` styling.
2. `onclick="window.location.href='...'"` for mouse clicks.
3. `role="link"` and `tabindex="0"` for accessibility.
4. `onkeydown` listeners checking for `Enter` and `Space` keys for full keyboard navigation.

---

## 💻 Section 5: Practical Coding & Operations

### Q18: What is the purpose of `manage.py`?
**Answer**: `manage.py` is Django's command-line management script. It wraps `django.core.management` and sets `DJANGO_SETTINGS_MODULE` so developers can run commands like `runserver`, `check`, and custom management scripts.

### Q19: What is the difference between `STATIC_URL` and `STATIC_ROOT`?
**Answer**:
- `STATIC_URL`: The public URL prefix used in templates to load static files (e.g. `/static/`).
- `STATIC_ROOT`: The absolute filesystem folder where `collectstatic` gathers all static assets for production deployment (e.g. `staticfiles/`).

### Q20: How are files uploaded and stored in the project?
**Answer**: File uploads (such as avatars and resource attachments) are handled in `apps/dashboard/views.py`. Files are validated against `MAX_UPLOAD_SIZE_MB` and stored in `media/uploads/YYYY/MM/`, which maps to `MEDIA_ROOT` in `config/settings.py`.

---

## 🌟 Top 5 Golden Answers to Impress Evaluators
1. **On MongoDB Architecture**: *"We chose MongoDB because polar data is diverse and polymorphic. To keep our code clean, we implemented the Repository Pattern in `database/repositories/base.py`, decoupling our views from the database driver."*
2. **On Authentication**: *"We built our own `MongoSessionMiddleware` that verifies session tokens in MongoDB and hashes passwords using PBKDF2 with SHA-256."*
3. **On Performance**: *"We use Tailwind CSS v4's ahead-of-time compiler to generate a lean CSS bundle and vanilla JavaScript for client-side filtering without heavy runtime frameworks."*
4. **On Code Organization**: *"All business logic is modularized inside `apps/`, keeping the root project clean, beginner-friendly, and maintainable."*
5. **On Resilience**: *"Our views feature graceful fallback handling so the platform remains fully functional even during network or database maintenance."*
