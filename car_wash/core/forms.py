from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Washer, Box, Order

class WasherCreationForm(UserCreationForm):
    position = forms.CharField(max_length=100, label='Должность')
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'position')

class OrderForm(forms.ModelForm): 
    class Meta:
        model = Order
        fields = ['client', 'service', 'washer', 'box', 'appointment_time']
        widgets = {
            'appointment_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['washer'].queryset = Washer.objects.filter(is_busy=False)
        self.fields['box'].queryset = Box.objects.filter(is_busy=False, is_active=True)