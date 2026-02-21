from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse
import uuid


# ─────────────────────────────────────────────
# KENYA COUNTIES
# ─────────────────────────────────────────────
KENYA_COUNTIES = [
    ('Baringo', 'Baringo'), ('Bomet', 'Bomet'), ('Bungoma', 'Bungoma'),
    ('Busia', 'Busia'), ('Elgeyo-Marakwet', 'Elgeyo-Marakwet'), ('Embu', 'Embu'),
    ('Garissa', 'Garissa'), ('Homa Bay', 'Homa Bay'), ('Isiolo', 'Isiolo'),
    ('Kajiado', 'Kajiado'), ('Kakamega', 'Kakamega'), ('Kericho', 'Kericho'),
    ('Kiambu', 'Kiambu'), ('Kilifi', 'Kilifi'), ('Kirinyaga', 'Kirinyaga'),
    ('Kisii', 'Kisii'), ('Kisumu', 'Kisumu'), ('Kitui', 'Kitui'),
    ('Kwale', 'Kwale'), ('Laikipia', 'Laikipia'), ('Lamu', 'Lamu'),
    ('Machakos', 'Machakos'), ('Makueni', 'Makueni'), ('Mandera', 'Mandera'),
    ('Marsabit', 'Marsabit'), ('Meru', 'Meru'), ('Migori', 'Migori'),
    ('Mombasa', 'Mombasa'), ("Murang'a", "Murang'a"), ('Nairobi', 'Nairobi'),
    ('Nakuru', 'Nakuru'), ('Nandi', 'Nandi'), ('Narok', 'Narok'),
    ('Nyamira', 'Nyamira'), ('Nyandarua', 'Nyandarua'), ('Nyeri', 'Nyeri'),
    ('Samburu', 'Samburu'), ('Siaya', 'Siaya'), ('Taita-Taveta', 'Taita-Taveta'),
    ('Tana River', 'Tana River'), ('Tharaka-Nithi', 'Tharaka-Nithi'),
    ('Trans Nzoia', 'Trans Nzoia'), ('Turkana', 'Turkana'),
    ('Uasin Gishu', 'Uasin Gishu'), ('Vihiga', 'Vihiga'), ('Wajir', 'Wajir'),
    ('West Pokot', 'West Pokot'),
]


# ─────────────────────────────────────────────
# FARMER / SELLER PROFILE
# ─────────────────────────────────────────────
class FarmerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farmer_profile')
    farm_name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    bio = models.TextField(blank=True, help_text="Tell buyers about your farm")
    phone = models.CharField(max_length=20)
    whatsapp = models.CharField(max_length=20, help_text="WhatsApp number (with country code e.g. 254712345678)")
    county = models.CharField(max_length=100, choices=KENYA_COUNTIES)
    sub_county = models.CharField(max_length=100, blank=True)
    profile_photo = models.ImageField(upload_to='farmers/profiles/', blank=True, null=True)
    farm_photo = models.ImageField(upload_to='farmers/farms/', blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.farm_name)
            slug = base_slug
            counter = 1
            while FarmerProfile.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('farm_profile', kwargs={'slug': self.slug})

    @property
    def whatsapp_link(self):
        number = self.whatsapp.replace('+', '').replace(' ', '').replace('-', '')
        return f"https://wa.me/{number}"

    @property
    def total_listings(self):
        return (self.crop_listings.filter(is_active=True).count() +
                self.animal_listings.filter(is_active=True).count() +
                self.land_listings.filter(is_active=True).count())

    def __str__(self):
        return f"{self.farm_name} — {self.county}"

    class Meta:
        verbose_name = "Farmer Profile"
        verbose_name_plural = "Farmer Profiles"
        ordering = ['-created_at']


# ─────────────────────────────────────────────
# CROP CATEGORIES
# ─────────────────────────────────────────────
class CropCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, default='🌽', help_text="Emoji icon for this category")
    description = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Crop Categories"
        ordering = ['name']


# ─────────────────────────────────────────────
# CROP LISTINGS
# ─────────────────────────────────────────────
class CropListing(models.Model):
    UNIT_CHOICES = [
        ('kg', 'Kilogram (kg)'),
        ('g', 'Gram (g)'),
        ('bag', 'Bag'),
        ('ton', 'Tonne'),
        ('crate', 'Crate'),
        ('bunch', 'Bunch'),
        ('piece', 'Piece'),
        ('litre', 'Litre'),
    ]
    AVAILABILITY_CHOICES = [
        ('in_stock', 'In Stock'),
        ('pre_order', 'Pre-Order (Coming Soon)'),
        ('seasonal', 'Seasonal'),
        ('out_of_stock', 'Out of Stock'),
    ]

    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='crop_listings')
    category = models.ForeignKey(CropCategory, on_delete=models.SET_NULL, null=True, related_name='listings')
    name = models.CharField(max_length=200)
    slug = models.SlugField(blank=True)
    description = models.TextField()
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2, help_text="Price in KES")
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default='kg')
    quantity_available = models.DecimalField(max_digits=10, decimal_places=2)
    minimum_order = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    bulk_available = models.BooleanField(default=False, help_text="Can supply in large/bulk quantities")
    bulk_minimum_kg = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                          help_text="Minimum kg for bulk orders")
    availability = models.CharField(max_length=20, choices=AVAILABILITY_CHOICES, default='in_stock')
    is_organic = models.BooleanField(default=False)
    harvest_date = models.DateField(null=True, blank=True)
    image1 = models.ImageField(upload_to='crops/', blank=True, null=True)
    image2 = models.ImageField(upload_to='crops/', blank=True, null=True)
    image3 = models.ImageField(upload_to='crops/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.name}-{self.farmer.farm_name}")
            slug = base_slug
            counter = 1
            while CropListing.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('crop_detail', kwargs={'slug': self.slug})

    def __str__(self):
        return f"{self.name} — {self.farmer.farm_name}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Crop Listing"
        verbose_name_plural = "Crop Listings"


# ─────────────────────────────────────────────
# ANIMAL PRODUCT CATEGORIES
# ─────────────────────────────────────────────
class AnimalCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, default='🐄')
    description = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Animal Categories"
        ordering = ['name']


# ─────────────────────────────────────────────
# ANIMAL PRODUCT LISTINGS
# ─────────────────────────────────────────────
class AnimalListing(models.Model):
    UNIT_CHOICES = [
        ('kg', 'Kilogram (kg)'),
        ('litre', 'Litre'),
        ('piece', 'Piece / Head'),
        ('tray', 'Tray (eggs)'),
        ('dozen', 'Dozen'),
        ('crate', 'Crate'),
        ('bag', 'Bag'),
    ]
    AVAILABILITY_CHOICES = [
        ('in_stock', 'In Stock'),
        ('pre_order', 'Pre-Order'),
        ('seasonal', 'Seasonal'),
        ('out_of_stock', 'Out of Stock'),
    ]

    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='animal_listings')
    category = models.ForeignKey(AnimalCategory, on_delete=models.SET_NULL, null=True, related_name='listings')
    name = models.CharField(max_length=200)
    slug = models.SlugField(blank=True)
    description = models.TextField()
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2, help_text="Price in KES")
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default='kg')
    quantity_available = models.DecimalField(max_digits=10, decimal_places=2)
    minimum_order = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    bulk_available = models.BooleanField(default=False)
    bulk_minimum = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    availability = models.CharField(max_length=20, choices=AVAILABILITY_CHOICES, default='in_stock')
    image1 = models.ImageField(upload_to='animals/', blank=True, null=True)
    image2 = models.ImageField(upload_to='animals/', blank=True, null=True)
    image3 = models.ImageField(upload_to='animals/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.name}-{self.farmer.farm_name}")
            slug = base_slug
            counter = 1
            while AnimalListing.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('animal_detail', kwargs={'slug': self.slug})

    def __str__(self):
        return f"{self.name} — {self.farmer.farm_name}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Animal Listing"
        verbose_name_plural = "Animal Listings"


# ─────────────────────────────────────────────
# LAND LISTINGS
# ─────────────────────────────────────────────
class LandListing(models.Model):
    LISTING_TYPE_CHOICES = [
        ('sale', 'For Sale'),
        ('lease', 'For Lease'),
        ('both', 'Sale or Lease'),
    ]
    SOIL_TYPE_CHOICES = [
        ('loam', 'Loam'),
        ('clay', 'Clay'),
        ('sandy', 'Sandy'),
        ('silt', 'Silt'),
        ('volcanic', 'Volcanic'),
        ('mixed', 'Mixed'),
        ('unknown', 'Unknown'),
    ]
    LAND_USE_CHOICES = [
        ('crop_farming', 'Crop Farming'),
        ('livestock', 'Livestock / Grazing'),
        ('mixed', 'Mixed Use'),
        ('horticulture', 'Horticulture'),
        ('agroforestry', 'Agroforestry'),
        ('fish_farming', 'Fish Farming'),
        ('greenhouse', 'Greenhouse Farming'),
    ]

    owner = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='land_listings')
    title = models.CharField(max_length=200)
    slug = models.SlugField(blank=True)
    listing_type = models.CharField(max_length=10, choices=LISTING_TYPE_CHOICES, default='lease')
    description = models.TextField()
    size_acres = models.DecimalField(max_digits=10, decimal_places=2)
    price = models.DecimalField(max_digits=12, decimal_places=2, help_text="Price in KES (total for sale, per month for lease)")
    price_negotiable = models.BooleanField(default=True)
    county = models.CharField(max_length=100, choices=KENYA_COUNTIES)
    sub_county = models.CharField(max_length=100, blank=True)
    nearest_town = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True,
                                   help_text="For map display (optional)")
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True,
                                    help_text="For map display (optional)")
    soil_type = models.CharField(max_length=20, choices=SOIL_TYPE_CHOICES, default='unknown')
    land_use = models.CharField(max_length=30, choices=LAND_USE_CHOICES, default='mixed')
    water_source = models.CharField(max_length=200, blank=True, help_text="E.g. River, Borehole, Rainfall")
    electricity = models.BooleanField(default=False)
    road_access = models.BooleanField(default=True)
    title_deed = models.BooleanField(default=False, help_text="Does land have a title deed?")
    image1 = models.ImageField(upload_to='land/', blank=True, null=True)
    image2 = models.ImageField(upload_to='land/', blank=True, null=True)
    image3 = models.ImageField(upload_to='land/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.title}-{self.county}")
            slug = base_slug
            counter = 1
            while LandListing.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('land_detail', kwargs={'slug': self.slug})

    def __str__(self):
        return f"{self.title} — {self.size_acres} acres in {self.county}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Land Listing"
        verbose_name_plural = "Land Listings"


# ─────────────────────────────────────────────
# BUYER INQUIRY
# ─────────────────────────────────────────────
class Inquiry(models.Model):
    INQUIRY_TYPE = [
        ('crop', 'Crop Product'),
        ('animal', 'Animal Product'),
        ('land', 'Land'),
    ]
    inquiry_type = models.CharField(max_length=10, choices=INQUIRY_TYPE)
    crop_listing = models.ForeignKey(CropListing, on_delete=models.SET_NULL, null=True, blank=True)
    animal_listing = models.ForeignKey(AnimalListing, on_delete=models.SET_NULL, null=True, blank=True)
    land_listing = models.ForeignKey(LandListing, on_delete=models.SET_NULL, null=True, blank=True)
    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='inquiries')
    buyer_name = models.CharField(max_length=200)
    buyer_phone = models.CharField(max_length=20)
    buyer_email = models.EmailField(blank=True)
    message = models.TextField()
    quantity_needed = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Inquiry from {self.buyer_name} to {self.farmer.farm_name}"

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Inquiries"
