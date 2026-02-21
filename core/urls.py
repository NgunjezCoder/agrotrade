from django.urls import path
from . import views

urlpatterns = [
    # Homepage
    path('', views.home, name='home'),

    # Crops
    path('crops/', views.crops_list, name='crops_list'),
    path('crops/<slug:slug>/', views.crop_detail, name='crop_detail'),

    # Animals
    path('animals/', views.animals_list, name='animals_list'),
    path('animals/<slug:slug>/', views.animal_detail, name='animal_detail'),

    # Land
    path('land/', views.land_list, name='land_list'),
    path('land/<slug:slug>/', views.land_detail, name='land_detail'),

    # Farmers
    path('farmers/', views.farmers_directory, name='farmers_directory'),
    path('farm/<slug:slug>/', views.farm_profile, name='farm_profile'),

    # Search
    path('search/', views.search, name='search'),

    # Auth & Registration
    path('register/', views.register_farmer, name='register_farmer'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Add Listings
    path('dashboard/add/crop/', views.add_crop, name='add_crop'),
    path('dashboard/add/animal/', views.add_animal, name='add_animal'),
    path('dashboard/add/land/', views.add_land, name='add_land'),

    # About
    path('about/', views.about, name='about'),
]
