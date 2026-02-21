from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from .models import (
    FarmerProfile, CropListing, AnimalListing,
    LandListing, CropCategory, AnimalCategory, Inquiry
)
from .forms import (
    FarmerRegistrationForm, UserRegistrationForm,
    CropListingForm, AnimalListingForm, LandListingForm,
    InquiryForm, FarmerProfileUpdateForm
)


# ─────────────────────────────────────────────
# HOMEPAGE
# ─────────────────────────────────────────────
def home(request):
    one_week_ago = timezone.now() - timedelta(days=7)

    featured_crops = CropListing.objects.filter(
        is_active=True, is_featured=True
    ).select_related('farmer')[:6]

    if featured_crops.count() < 6:
        featured_crops = CropListing.objects.filter(
            is_active=True
        ).select_related('farmer').order_by('-created_at')[:6]

    featured_animals = AnimalListing.objects.filter(
        is_active=True, is_featured=True
    ).select_related('farmer')[:4]

    if featured_animals.count() < 4:
        featured_animals = AnimalListing.objects.filter(
            is_active=True
        ).select_related('farmer').order_by('-created_at')[:4]

    featured_land = LandListing.objects.filter(
        is_active=True
    ).select_related('owner').order_by('-created_at')[:3]

    new_crops = CropListing.objects.filter(
        is_active=True, created_at__gte=one_week_ago
    ).count()

    new_animals = AnimalListing.objects.filter(
        is_active=True, created_at__gte=one_week_ago
    ).count()

    crop_categories = CropCategory.objects.annotate(
        listing_count=Count('listings')
    ).order_by('-listing_count')[:8]

    animal_categories = AnimalCategory.objects.annotate(
        listing_count=Count('listings')
    ).order_by('-listing_count')[:6]

    stats = {
        'total_farmers': FarmerProfile.objects.filter(is_active=True).count(),
        'total_crops': CropListing.objects.filter(is_active=True).count(),
        'total_animals': AnimalListing.objects.filter(is_active=True).count(),
        'total_land': LandListing.objects.filter(is_active=True).count(),
        'counties_covered': FarmerProfile.objects.filter(
            is_active=True).values('county').distinct().count(),
        'new_this_week': new_crops + new_animals,
    }

    context = {
        'featured_crops': featured_crops,
        'featured_animals': featured_animals,
        'featured_land': featured_land,
        'crop_categories': crop_categories,
        'animal_categories': animal_categories,
        'stats': stats,
    }
    return render(request, 'core/home.html', context)


# ─────────────────────────────────────────────
# CROPS MARKETPLACE
# ─────────────────────────────────────────────
def crops_list(request):
    listings = CropListing.objects.filter(is_active=True).select_related('farmer', 'category')

    category_slug = request.GET.get('category')
    county = request.GET.get('county')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    bulk_only = request.GET.get('bulk_only')
    organic_only = request.GET.get('organic_only')
    availability = request.GET.get('availability')
    sort = request.GET.get('sort', 'newest')

    if category_slug:
        listings = listings.filter(category__slug=category_slug)
    if county:
        listings = listings.filter(farmer__county=county)
    if min_price:
        listings = listings.filter(price_per_unit__gte=min_price)
    if max_price:
        listings = listings.filter(price_per_unit__lte=max_price)
    if bulk_only:
        listings = listings.filter(bulk_available=True)
    if organic_only:
        listings = listings.filter(is_organic=True)
    if availability:
        listings = listings.filter(availability=availability)

    sort_options = {
        'newest': '-created_at',
        'oldest': 'created_at',
        'price_low': 'price_per_unit',
        'price_high': '-price_per_unit',
        'popular': '-views_count',
    }
    listings = listings.order_by(sort_options.get(sort, '-created_at'))

    categories = CropCategory.objects.all()
    from .models import KENYA_COUNTIES

    context = {
        'listings': listings,
        'categories': categories,
        'counties': KENYA_COUNTIES,
        'selected_category': category_slug,
        'selected_county': county,
        'sort': sort,
        'total_count': listings.count(),
        'page_title': 'Crop Products',
        'page_type': 'crops',
    }
    return render(request, 'core/crops_list.html', context)


def crop_detail(request, slug):
    listing = get_object_or_404(CropListing, slug=slug, is_active=True)
    listing.views_count += 1
    listing.save(update_fields=['views_count'])

    related = CropListing.objects.filter(
        category=listing.category, is_active=True
    ).exclude(id=listing.id)[:4]

    inquiry_form = InquiryForm()

    if request.method == 'POST':
        inquiry_form = InquiryForm(request.POST)
        if inquiry_form.is_valid():
            inquiry = inquiry_form.save(commit=False)
            inquiry.inquiry_type = 'crop'
            inquiry.crop_listing = listing
            inquiry.farmer = listing.farmer
            inquiry.save()
            messages.success(request, "Your inquiry has been sent! The farmer will contact you soon.")
            return redirect('crop_detail', slug=slug)

    context = {
        'listing': listing,
        'related': related,
        'inquiry_form': inquiry_form,
    }
    return render(request, 'core/crop_detail.html', context)


# ─────────────────────────────────────────────
# ANIMAL PRODUCTS MARKETPLACE
# ─────────────────────────────────────────────
def animals_list(request):
    listings = AnimalListing.objects.filter(is_active=True).select_related('farmer', 'category')

    category_slug = request.GET.get('category')
    county = request.GET.get('county')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    bulk_only = request.GET.get('bulk_only')
    sort = request.GET.get('sort', 'newest')

    if category_slug:
        listings = listings.filter(category__slug=category_slug)
    if county:
        listings = listings.filter(farmer__county=county)
    if min_price:
        listings = listings.filter(price_per_unit__gte=min_price)
    if max_price:
        listings = listings.filter(price_per_unit__lte=max_price)
    if bulk_only:
        listings = listings.filter(bulk_available=True)

    sort_options = {
        'newest': '-created_at',
        'price_low': 'price_per_unit',
        'price_high': '-price_per_unit',
        'popular': '-views_count',
    }
    listings = listings.order_by(sort_options.get(sort, '-created_at'))

    categories = AnimalCategory.objects.all()
    from .models import KENYA_COUNTIES

    context = {
        'listings': listings,
        'categories': categories,
        'counties': KENYA_COUNTIES,
        'selected_category': category_slug,
        'selected_county': county,
        'sort': sort,
        'total_count': listings.count(),
        'page_title': 'Animal Products',
        'page_type': 'animals',
    }
    return render(request, 'core/animals_list.html', context)


def animal_detail(request, slug):
    listing = get_object_or_404(AnimalListing, slug=slug, is_active=True)
    listing.views_count += 1
    listing.save(update_fields=['views_count'])

    related = AnimalListing.objects.filter(
        category=listing.category, is_active=True
    ).exclude(id=listing.id)[:4]

    inquiry_form = InquiryForm()

    if request.method == 'POST':
        inquiry_form = InquiryForm(request.POST)
        if inquiry_form.is_valid():
            inquiry = inquiry_form.save(commit=False)
            inquiry.inquiry_type = 'animal'
            inquiry.animal_listing = listing
            inquiry.farmer = listing.farmer
            inquiry.save()
            messages.success(request, "Your inquiry has been sent!")
            return redirect('animal_detail', slug=slug)

    context = {
        'listing': listing,
        'related': related,
        'inquiry_form': inquiry_form,
    }
    return render(request, 'core/animal_detail.html', context)


# ─────────────────────────────────────────────
# LAND LISTINGS
# ─────────────────────────────────────────────
def land_list(request):
    listings = LandListing.objects.filter(is_active=True).select_related('owner')

    listing_type = request.GET.get('listing_type')
    county = request.GET.get('county')
    min_size = request.GET.get('min_size')
    max_size = request.GET.get('max_size')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    land_use = request.GET.get('land_use')
    has_water = request.GET.get('has_water')
    has_title = request.GET.get('has_title')
    sort = request.GET.get('sort', 'newest')

    if listing_type:
        listings = listings.filter(listing_type=listing_type)
    if county:
        listings = listings.filter(county=county)
    if min_size:
        listings = listings.filter(size_acres__gte=min_size)
    if max_size:
        listings = listings.filter(size_acres__lte=max_size)
    if min_price:
        listings = listings.filter(price__gte=min_price)
    if max_price:
        listings = listings.filter(price__lte=max_price)
    if land_use:
        listings = listings.filter(land_use=land_use)
    if has_water:
        listings = listings.exclude(water_source='')
    if has_title:
        listings = listings.filter(title_deed=True)

    sort_options = {
        'newest': '-created_at',
        'price_low': 'price',
        'price_high': '-price',
        'size_large': '-size_acres',
        'size_small': 'size_acres',
    }
    listings = listings.order_by(sort_options.get(sort, '-created_at'))

    # Get land listings with coordinates for map
    map_listings = listings.filter(
        latitude__isnull=False, longitude__isnull=False
    ).values('id', 'title', 'latitude', 'longitude', 'price',
             'size_acres', 'listing_type', 'county', 'slug')

    from .models import KENYA_COUNTIES
    context = {
        'listings': listings,
        'map_listings': list(map_listings),
        'counties': KENYA_COUNTIES,
        'land_use_choices': LandListing.LAND_USE_CHOICES,
        'listing_type_choices': LandListing.LISTING_TYPE_CHOICES,
        'selected_county': county,
        'selected_type': listing_type,
        'sort': sort,
        'total_count': listings.count(),
    }
    return render(request, 'core/land_list.html', context)


def land_detail(request, slug):
    listing = get_object_or_404(LandListing, slug=slug, is_active=True)
    listing.views_count += 1
    listing.save(update_fields=['views_count'])

    related = LandListing.objects.filter(
        county=listing.county, is_active=True
    ).exclude(id=listing.id)[:3]

    inquiry_form = InquiryForm()

    if request.method == 'POST':
        inquiry_form = InquiryForm(request.POST)
        if inquiry_form.is_valid():
            inquiry = inquiry_form.save(commit=False)
            inquiry.inquiry_type = 'land'
            inquiry.land_listing = listing
            inquiry.farmer = listing.owner
            inquiry.save()
            messages.success(request, "Your inquiry has been sent!")
            return redirect('land_detail', slug=slug)

    context = {
        'listing': listing,
        'related': related,
        'inquiry_form': inquiry_form,
    }
    return render(request, 'core/land_detail.html', context)


# ─────────────────────────────────────────────
# FARMER PROFILE (STOREFRONT)
# ─────────────────────────────────────────────
def farm_profile(request, slug):
    profile = get_object_or_404(FarmerProfile, slug=slug, is_active=True)
    crops = profile.crop_listings.filter(is_active=True).order_by('-created_at')
    animals = profile.animal_listings.filter(is_active=True).order_by('-created_at')
    land = profile.land_listings.filter(is_active=True).order_by('-created_at')

    context = {
        'profile': profile,
        'crops': crops,
        'animals': animals,
        'land': land,
        'total_listings': crops.count() + animals.count() + land.count(),
    }
    return render(request, 'core/farm_profile.html', context)


def farmers_directory(request):
    farmers = FarmerProfile.objects.filter(is_active=True).annotate(
        crops_count=Count('crop_listings'),
        animals_count=Count('animal_listings'),
        land_count=Count('land_listings'),
    )

    county = request.GET.get('county')
    search = request.GET.get('q')

    if county:
        farmers = farmers.filter(county=county)
    if search:
        farmers = farmers.filter(
            Q(farm_name__icontains=search) |
            Q(bio__icontains=search) |
            Q(county__icontains=search)
        )

    farmers = farmers.order_by('-is_verified', '-created_at')
    from .models import KENYA_COUNTIES

    context = {
        'farmers': farmers,
        'counties': KENYA_COUNTIES,
        'selected_county': county,
    }
    return render(request, 'core/farmers_directory.html', context)


# ─────────────────────────────────────────────
# SEARCH
# ─────────────────────────────────────────────
def search(request):
    query = request.GET.get('q', '').strip()
    search_type = request.GET.get('type', 'all')
    county = request.GET.get('county', '')

    crops = []
    animals = []
    land = []
    farmers = []

    if query:
        if search_type in ('all', 'crops'):
            crops = CropListing.objects.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(category__name__icontains=query) |
                Q(farmer__county__icontains=query) |
                Q(farmer__farm_name__icontains=query),
                is_active=True
            ).select_related('farmer', 'category')
            if county:
                crops = crops.filter(farmer__county=county)

        if search_type in ('all', 'animals'):
            animals = AnimalListing.objects.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(category__name__icontains=query) |
                Q(farmer__county__icontains=query),
                is_active=True
            ).select_related('farmer', 'category')
            if county:
                animals = animals.filter(farmer__county=county)

        if search_type in ('all', 'land'):
            land = LandListing.objects.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(county__icontains=query) |
                Q(nearest_town__icontains=query),
                is_active=True
            ).select_related('owner')
            if county:
                land = land.filter(county=county)

        if search_type in ('all', 'farmers'):
            farmers = FarmerProfile.objects.filter(
                Q(farm_name__icontains=query) |
                Q(bio__icontains=query) |
                Q(county__icontains=query),
                is_active=True
            )
            if county:
                farmers = farmers.filter(county=county)

    total_results = len(crops) + len(animals) + len(land) + len(farmers)
    from .models import KENYA_COUNTIES

    context = {
        'query': query,
        'search_type': search_type,
        'selected_county': county,
        'crops': crops,
        'animals': animals,
        'land': land,
        'farmers': farmers,
        'total_results': total_results,
        'counties': KENYA_COUNTIES,
    }
    return render(request, 'core/search_results.html', context)


# ─────────────────────────────────────────────
# REGISTRATION & AUTH
# ─────────────────────────────────────────────
def register_farmer(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        profile_form = FarmerRegistrationForm(request.POST, request.FILES)

        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password1'])
            user.save()

            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()

            login(request, user)
            messages.success(request,
                f"Welcome to AgroTrade, {profile.farm_name}! "
                f"Share your farm profile: {request.build_absolute_uri(profile.get_absolute_url())}"
            )
            return redirect('dashboard')
    else:
        user_form = UserRegistrationForm()
        profile_form = FarmerRegistrationForm()

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'step': 1,
    }
    return render(request, 'core/register.html', context)


# ─────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────
@login_required
def dashboard(request):
    try:
        profile = request.user.farmer_profile
    except FarmerProfile.DoesNotExist:
        messages.warning(request, "Please complete your farmer profile.")
        return redirect('register_farmer')

    crops = profile.crop_listings.filter(is_active=True).order_by('-created_at')
    animals = profile.animal_listings.filter(is_active=True).order_by('-created_at')
    land = profile.land_listings.filter(is_active=True).order_by('-created_at')
    inquiries = profile.inquiries.filter(is_read=False).order_by('-created_at')[:5]

    context = {
        'profile': profile,
        'crops': crops,
        'animals': animals,
        'land': land,
        'inquiries': inquiries,
        'total_views': (
            sum(c.views_count for c in crops) +
            sum(a.views_count for a in animals) +
            sum(l.views_count for l in land)
        ),
        'share_url': request.build_absolute_uri(profile.get_absolute_url()),
    }
    return render(request, 'core/dashboard.html', context)


# ─────────────────────────────────────────────
# ADD LISTINGS
# ─────────────────────────────────────────────
@login_required
def add_crop(request):
    try:
        profile = request.user.farmer_profile
    except FarmerProfile.DoesNotExist:
        return redirect('register_farmer')

    if request.method == 'POST':
        form = CropListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.farmer = profile
            listing.save()
            messages.success(request, f"'{listing.name}' has been listed successfully!")
            return redirect('dashboard')
    else:
        form = CropListingForm()

    return render(request, 'core/add_listing.html', {
        'form': form,
        'listing_type': 'Crop Product',
        'step_number': 1,
    })


@login_required
def add_animal(request):
    try:
        profile = request.user.farmer_profile
    except FarmerProfile.DoesNotExist:
        return redirect('register_farmer')

    if request.method == 'POST':
        form = AnimalListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.farmer = profile
            listing.save()
            messages.success(request, f"'{listing.name}' has been listed successfully!")
            return redirect('dashboard')
    else:
        form = AnimalListingForm()

    return render(request, 'core/add_listing.html', {
        'form': form,
        'listing_type': 'Animal Product',
        'step_number': 1,
    })


@login_required
def add_land(request):
    try:
        profile = request.user.farmer_profile
    except FarmerProfile.DoesNotExist:
        return redirect('register_farmer')

    if request.method == 'POST':
        form = LandListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = profile
            listing.save()
            messages.success(request, f"Land listing '{listing.title}' posted successfully!")
            return redirect('dashboard')
    else:
        form = LandListingForm()

    return render(request, 'core/add_listing.html', {
        'form': form,
        'listing_type': 'Land',
        'step_number': 1,
    })


# ─────────────────────────────────────────────
# ABOUT
# ─────────────────────────────────────────────
def about(request):
    return render(request, 'core/about.html')
