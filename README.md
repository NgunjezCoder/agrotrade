# 🌱 AgroTrade — Complete Setup & Deployment Guide

## What You Have
A complete Django + MySQL web application with:
- Homepage with hero, categories, featured listings, stats
- Crop products marketplace (browse, filter, search)
- Animal products marketplace
- Land listings with interactive Leaflet map
- Farmer storefronts (shareable profile pages)
- Farmer registration & dashboard
- Search across all listings
- Admin panel to manage everything
- Mobile-first responsive design

---

## Step 1: Set Up Your Server / Hosting

### Option A — Railway.app (Recommended, Free to Start)
1. Go to https://railway.app and sign up with GitHub
2. Click "New Project" → "Deploy from GitHub repo"
3. Upload this code to a GitHub repo first (see Step 2)
4. Railway will auto-detect Django and deploy it

### Option B — PythonAnywhere (Also free)
1. Go to https://www.pythonanywhere.com and sign up free
2. Open a "Bash" console
3. Clone your repo or upload files
4. Follow their Django setup guide at: pythonanywhere.com/wiki/DjangoTutorial

### Option C — Your Own VPS (DigitalOcean, Linode, etc.)
- A $6/month Droplet on DigitalOcean is more than enough to start

---

## Step 2: Upload Code to GitHub
```bash
# In the agrotrade folder on your computer:
git init
git add .
git commit -m "Initial AgroTrade commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/agrotrade.git
git push -u origin main
```

---

## Step 3: Set Up MySQL Database

### On Railway:
Railway provides MySQL as a plugin:
1. In your Railway project → "Add Plugin" → "MySQL"
2. Copy the connection string variables
3. Add them to your Railway environment variables (see Step 4)

### On PythonAnywhere:
1. Go to "Databases" tab
2. Create a MySQL database (free tier available)
3. Note the database name, username, password, host

### On your own server:
```sql
CREATE DATABASE agrotrade_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'agrotrade_user'@'localhost' IDENTIFIED BY 'your_strong_password_here';
GRANT ALL PRIVILEGES ON agrotrade_db.* TO 'agrotrade_user'@'localhost';
FLUSH PRIVILEGES;
```

---

## Step 4: Set Environment Variables

Copy `.env.example` to `.env` and fill in your values:
```bash
cp .env.example .env
nano .env   # Edit the file
```

Fill in:
```
SECRET_KEY=generate-a-random-50-character-string-here
DEBUG=False
DB_NAME=agrotrade_db
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
ALLOWED_HOSTS=yourdomain.co.ke,www.yourdomain.co.ke
```

**Generate SECRET_KEY:**
```python
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## Step 5: Install Dependencies & Run Migrations
```bash
# Navigate to the project folder
cd agrotrade

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install all packages
pip install -r requirements.txt

# Run database migrations (creates all tables)
python manage.py migrate

# Create your admin account
python manage.py createsuperuser
# Enter: username, email, password

# Collect static files
python manage.py collectstatic --noinput

# Test locally
python manage.py runserver
# Open: http://localhost:8000
```

---

## Step 6: Add Seed Data (Categories)

Run these in Django shell to add default categories:
```bash
python manage.py shell
```
Then paste this:
```python
from core.models import CropCategory, AnimalCategory

# Crop categories
crops = [
    ('Vegetables', '🥬'), ('Cereals & Grains', '🌾'),
    ('Fruits', '🍎'), ('Legumes', '🫘'),
    ('Tubers & Roots', '🥔'), ('Spices & Herbs', '🌿'),
    ('Oilseeds', '🌻'), ('Horticulture', '🌸'),
]
for name, icon in crops:
    CropCategory.objects.get_or_create(name=name, defaults={'icon': icon})

# Animal categories
animals = [
    ('Dairy (Milk)', '🥛'), ('Eggs', '🥚'),
    ('Beef', '🥩'), ('Poultry', '🍗'),
    ('Pork', '🐷'), ('Honey', '🍯'),
    ('Fish', '🐟'), ('Live Animals', '🐄'),
]
for name, icon in animals:
    AnimalCategory.objects.get_or_create(name=name, defaults={'icon': icon})

print("✅ Categories created!")
exit()
```

---

## Step 7: Configure Domain

1. Buy domain at: https://www.kenic.or.ke (for .co.ke) or Namecheap/GoDaddy
2. Point DNS to your server IP
3. Set up SSL/HTTPS (free with Let's Encrypt):
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d agrotrade.co.ke -d www.agrotrade.co.ke
```

---

## Step 8: Run in Production (with Gunicorn)
```bash
# Start the server
gunicorn agrotrade.wsgi:application --bind 0.0.0.0:8000 --workers 3

# Or use the management command
python manage.py runserver 0.0.0.0:8000
```

---

## Admin Panel

Access your admin panel at: `yourdomain.co.ke/admin`

From the admin you can:
- ✅ View and manage all farmer registrations
- ✅ Approve/verify farmers (tick the "is_verified" checkbox)
- ✅ Feature listings on the homepage (tick "is_featured")
- ✅ View all buyer inquiries
- ✅ Manage all categories
- ✅ Delete or deactivate any listing

---

## File Structure Explained

```
agrotrade/
├── manage.py              ← Run Django commands with this
├── requirements.txt       ← All Python packages needed
├── .env.example           ← Copy to .env with your settings
├── agrotrade/
│   ├── settings.py        ← Main configuration
│   ├── urls.py            ← Main URL routing
│   └── wsgi.py            ← Production server entry point
├── core/
│   ├── models.py          ← Database tables (Farmer, Crop, Animal, Land)
│   ├── views.py           ← Page logic for every page
│   ├── urls.py            ← URL patterns for all pages
│   ├── forms.py           ← Registration and listing forms
│   └── admin.py           ← Admin panel configuration
├── templates/core/
│   ├── base.html          ← Master template (navbar, footer)
│   ├── home.html          ← Homepage
│   ├── land_list.html     ← Land listings with map
│   ├── farm_profile.html  ← Farmer storefront page
│   ├── dashboard.html     ← Farmer dashboard
│   └── ...                ← Other page templates
├── static/
│   ├── css/style.css      ← Full design system
│   └── js/main.js         ← Interactive features + map
└── media/                 ← Uploaded photos stored here
```

---

## URL Map

| URL | Page |
|-----|------|
| `/` | Homepage |
| `/crops/` | Crop products marketplace |
| `/animals/` | Animal products marketplace |
| `/land/` | Land listings with map |
| `/farmers/` | Farmer directory |
| `/farm/john-kamau/` | John Kamau's farm storefront |
| `/search/?q=tomatoes` | Search results |
| `/register/` | Farmer registration |
| `/dashboard/` | Farmer dashboard |
| `/admin/` | Admin panel |

---

## V2 Features to Add Later

These are ready to build whenever you are:

1. **M-Pesa Integration** — Accept payments via Safaricom Daraja API
2. **SMS Notifications** — Alert farmers of new inquiries via Africa's Talking API
3. **Reviews & Ratings** — Buyers rate farmers after purchase
4. **Featured Listings** — Paid promotion for farmers
5. **Seasonal Products Widget** — Show what's in season
6. **Bulk Order Requests** — Large buyers post their requirements
7. **Price Analytics** — Show price trends for products by county
8. **Mobile App** — Convert to PWA (Progressive Web App) with minimal extra code

---

## Support & Questions

If you get stuck on deployment:
- Django docs: https://docs.djangoproject.com
- Railway docs: https://docs.railway.app
- PythonAnywhere Django: https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/

---

Built with ❤️ for Kenyan farmers.
