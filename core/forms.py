from django import forms
from .models import House


class HouseForm(forms.ModelForm):
    # Extra location fields (not on House model directly)
    county = forms.CharField(max_length=100, required=False)
    town = forms.CharField(max_length=100, required=False)
    area = forms.CharField(max_length=100, required=False)

    class Meta:
        model = House
        fields = ['title', 'house_type', 'rent_price',
                  'bedrooms', 'bathrooms', 'is_furnished',
                  'description', 'status']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pre-fill location fields from instance
        if self.instance and self.instance.location:
            self.fields['county'].initial = self.instance.location.county
            self.fields['town'].initial = self.instance.location.town
            self.fields['area'].initial = self.instance.location.area
