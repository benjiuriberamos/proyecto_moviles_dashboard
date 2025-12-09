"""
Forms Module

Contains Django forms for data validation and rendering.
"""

from django import forms


class ProductForm(forms.Form):
    """
    Form for creating and editing products.
    
    Validates product data before saving to Firestore.
    """
    
    name = forms.CharField(
        max_length=200,
        label='Nombre',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre del producto'
        })
    )
    
    description = forms.CharField(
        label='Descripción',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Descripción del producto',
            'rows': 4
        })
    )
    
    image_url = forms.URLField(
        label='URL de Imagen',
        required=False,
        widget=forms.URLInput(attrs={
            'class': 'form-control',
            'placeholder': 'https://ejemplo.com/imagen.jpg'
        })
    )
    
    price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label='Precio',
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0.00',
            'step': '0.01'
        })
    )
    
    category = forms.CharField(
        max_length=100,
        label='Categoría',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Categoría del producto'
        })
    )
    
    active = forms.BooleanField(
        label='Activo',
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )

