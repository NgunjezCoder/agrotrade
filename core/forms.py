from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import FarmerProfile, CropListing, AnimalListing, LandListing, Inquiry


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
        self.fields['first_name'].widget.attrs['placeholder'] = 'Your first name'
        self.fields['last_name'].widget.attrs['placeholder'] = 'Your last name'
        self.fields['email'].widget.attrs['placeholder'] = 'your@email.com'
        self.fields['username'].widget.attrs['placeholder'] = 'Choose a username'


class FarmerRegistrationForm(forms.ModelForm):
    class Meta:
        model = FarmerProfile
        fields = [
            'farm_name', 'bio', 'phone', 'whatsapp',
            'county', 'sub_county', 'profile_photo', 'farm_photo'
        ]
        widgets = {
            'farm_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Kamau Fresh Farms'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Tell buyers about your farm, what you grow, your farming methods...'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '0712 345 678'
            }),
            'whatsapp': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '254712345678 (with country code)'
            }),
            'county': forms.Select(attrs={'class': 'form-select'}),
            'sub_county': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Kikuyu'
            }),
            'profile_photo': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'farm_photo': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class FarmerProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = FarmerProfile
        fields = [
            'farm_name', 'bio', 'phone', 'whatsapp',
            'county', 'sub_county', 'profile_photo', 'farm_photo'
        ]
        widgets = {
            'farm_name': forms.TextInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'whatsapp': forms.TextInput(attrs={'class': 'form-control'}),
            'county': forms.Select(attrs={'class': 'form-select'}),
            'sub_county': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_photo': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'farm_photo': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class CropListingForm(forms.ModelForm):
    class Meta:
        model = CropListing
        fields = [
            'category', 'name', 'description', 'price_per_unit', 'unit',
            'quantity_available', 'minimum_order', 'bulk_available',
            'bulk_minimum_kg', 'availability', 'is_organic', 'harvest_date',
            'image1', 'image2', 'image3'
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Fresh Tomatoes'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': 'Describe your product — variety, quality, how it was grown...'
            }),
            'price_per_unit': forms.NumberInput(attrs={
                'class': 'form-control', 'placeholder': 'Price in KES', 'step': '0.01'
            }),
            'unit': forms.Select(attrs={'class': 'form-select'}),
            'quantity_available': forms.NumberInput(attrs={
                'class': 'form-control', 'placeholder': 'How much do you have?', 'step': '0.01'
            }),
            'minimum_order': forms.NumberInput(attrs={
                'class': 'form-control', 'placeholder': 'Min. order quantity', 'step': '0.01'
            }),
            'bulk_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'bulk_minimum_kg': forms.NumberInput(attrs={
                'class': 'form-control', 'placeholder': 'Min. kg for bulk (optional)', 'step': '0.01'
            }),
            'availability': forms.Select(attrs={'class': 'form-select'}),
            'is_organic': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'harvest_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'image1': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'image2': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'image3': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class AnimalListingForm(forms.ModelForm):
    class Meta:
        model = AnimalListing
        fields = [
            'category', 'name', 'description', 'price_per_unit', 'unit',
            'quantity_available', 'minimum_order', 'bulk_available',
            'bulk_minimum', 'availability', 'image1', 'image2', 'image3'
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Fresh Cow Milk'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': 'Describe your product — breed, feeding method, quality...'
            }),
            'price_per_unit': forms.NumberInput(attrs={
                'class': 'form-control', 'placeholder': 'Price in KES', 'step': '0.01'
            }),
            'unit': forms.Select(attrs={'class': 'form-select'}),
            'quantity_available': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01'
            }),
            'minimum_order': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01'
            }),
            'bulk_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'bulk_minimum': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01'
            }),
            'availability': forms.Select(attrs={'class': 'form-select'}),
            'image1': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'image2': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'image3': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class LandListingForm(forms.ModelForm):
    class Meta:
        model = LandListing
        fields = [
            'title', 'listing_type', 'description', 'size_acres', 'price',
            'price_negotiable', 'county', 'sub_county', 'nearest_town',
            'latitude', 'longitude', 'soil_type', 'land_use',
            'water_source', 'electricity', 'road_access', 'title_deed',
            'image1', 'image2', 'image3'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Fertile 5-Acre Farm in Nakuru'
            }),
            'listing_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': 'Describe the land — soil quality, access, surroundings...'
            }),
            'size_acres': forms.NumberInput(attrs={
                'class': 'form-control', 'placeholder': 'Size in acres', 'step': '0.01'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Price in KES (total for sale, monthly for lease)',
                'step': '0.01'
            }),
            'price_negotiable': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'county': forms.Select(attrs={'class': 'form-select'}),
            'sub_county': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sub-county'}),
            'nearest_town': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Nearest town/market'
            }),
            'latitude': forms.NumberInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. -1.2921', 'step': 'any'
            }),
            'longitude': forms.NumberInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. 36.8219', 'step': 'any'
            }),
            'soil_type': forms.Select(attrs={'class': 'form-select'}),
            'land_use': forms.Select(attrs={'class': 'form-select'}),
            'water_source': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. River nearby, Borehole on-site'
            }),
            'electricity': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'road_access': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'title_deed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'image1': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'image2': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'image3': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class InquiryForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ['buyer_name', 'buyer_phone', 'buyer_email', 'quantity_needed', 'message']
        widgets = {
            'buyer_name': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Your full name'
            }),
            'buyer_phone': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Your phone number'
            }),
            'buyer_email': forms.EmailInput(attrs={
                'class': 'form-control', 'placeholder': 'Your email (optional)'
            }),
            'quantity_needed': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. 50kg, 200 litres'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Any specific requirements, delivery questions...'
            }),
        }
