from django import forms

class WasteInputForm(forms.Form):
    raw_material = forms.ChoiceField(
        choices=[
            ('', '-- Select Material --'),
            ('Iron Ore',    'Iron Ore'),
            ('Coal',        'Coal'),
            ('Limestone',   'Limestone'),
            ('Steel Scrap', 'Steel Scrap'),
            ('Coke',        'Coke'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    production_process = forms.ChoiceField(
        choices=[
            ('', '-- Select Process --'),
            ('Melting', 'Melting'),
            ('Casting', 'Casting'),
            ('Rolling', 'Rolling'),
            ('Heating', 'Heating'),
            ('Cutting', 'Cutting'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    material_quantity_kg = forms.FloatField(
        label='Material Quantity (kg)',
        min_value=200, max_value=2000,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '200 – 2000'})
    )
    temperature_c = forms.FloatField(
        label='Temperature (°C)',
        min_value=300, max_value=1650,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '300 – 1650'})
    )
    production_time_hr = forms.FloatField(
        label='Production Time (hours)',
        min_value=0.5, max_value=12,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.5 – 12'})
    )
    waste_type = forms.ChoiceField(
        choices=[
            ('', '-- Select Waste Type --'),
            ('Slag',        'Slag'),
            ('Dust',        'Dust'),
            ('Scale',       'Scale'),
            ('Metal Scrap', 'Metal Scrap'),
            ('Ash',         'Ash'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    waste_quantity_kg = forms.FloatField(
        label='Waste Quantity (kg)',
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 150'})
    )
    hazardous = forms.BooleanField(
        required=False,
        label='Is Hazardous?',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    recyclable = forms.BooleanField(
        required=False,
        label='Is Recyclable?',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
