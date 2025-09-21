from django import forms
from . models import *
from django.contrib.auth.forms import UserCreationForm

class NotesForm(forms.ModelForm):
    class Meta:
        model = Notes
        fields = ['title', 'description']

class DateInput(forms.DateInput):
    input_type = 'date'

class HomeworkForm(forms.ModelForm):
    class Meta:
        model = Homework
        widgets = {'due': DateInput()}
        fields = ['subject', 'title', 'description', 'due','is_finished']

class DashboardForm(forms.Form):
    text = forms.CharField(max_length=100, label="Search:")


class TodoForm(forms.ModelForm):
    class Meta:
        model = Todo
        fields = ['title', 'is_finished']

class ConversionForm(forms.Form):
    CHOICES = [('length', 'Length'), ('mass', 'Mass'), ('temperature', 'Temperature')]
    measurement = forms.ChoiceField(choices=CHOICES, widget=forms.RadioSelect, label="Select measurement type:")

class ConversionLengthForm(forms.Form):
    CHOICES = [('meter', 'Meter'), ('kilometer', 'Kilometer'), ('centimeter', 'Centimeter'), ('millimeter', 'Millimeter'), ('mile', 'Mile'), ('yard', 'Yard'), ('foot', 'Foot'), ('inch', 'Inch')]
    input = forms.CharField(required=False, label=False,widget=forms.TextInput(attrs ={'type':'number','placeholder':'Enter value to convert'}))
    measure = forms.CharField(label=False, widget=forms.Select(choices=CHOICES))
    convert_to = forms.CharField(label=False, widget=forms.Select(choices=CHOICES))

class ConversionMassForm(forms.Form):
    CHOICES = [('kilogram', 'Kilogram'), ('gram', 'Gram'), ('milligram', 'Milligram'), ('pound', 'Pound'), ('ounce', 'Ounce')]
    input = forms.CharField(required=False, label=False,widget=forms.TextInput(attrs ={'type':'number','placeholder':'Enter value to convert'}))
    measure = forms.CharField(label=False, widget=forms.Select(choices=CHOICES))
    convert_to = forms.CharField(label=False, widget=forms.Select(choices=CHOICES))

class ConversionTemperatureForm(forms.Form):
    CHOICES = [('celsius', 'Celsius'), ('fahrenheit', 'Fahrenheit'), ('kelvin', 'Kelvin')]
    input = forms.CharField(required=False, label=False,widget=forms.TextInput(attrs ={'type':'number','placeholder':'Enter value to convert'}))
    measure = forms.CharField(label=False, widget=forms.Select(choices=CHOICES))
    convert_to = forms.CharField(label=False, widget=forms.Select(choices=CHOICES))


class UserRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']