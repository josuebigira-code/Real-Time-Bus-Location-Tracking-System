from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from buses.models import Bus
from drivers.models import Driver
from routes.models import BusStop, Fare, Route, RouteStop, Schedule, TransportOperator
from tracking.models import Trip, BusLocation


class RegistrationForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    phone_number = forms.CharField(max_length=20, required=False)
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')
        self.fields['username'].help_text = 'Choose a unique username you can remember.'
        self.fields['password'].help_text = 'Create your own password. Do not share it with other users.'

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('That username is already in use.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if not email:
            raise forms.ValidationError('An email address is required.')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('That email address is already in use.')
        return email

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password')
        confirm_password = cleaned.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', 'The passwords do not match.')
        if password:
            try:
                validate_password(password)
            except ValidationError as error:
                self.add_error('password', error)
        return cleaned


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))


class BusForm(forms.ModelForm):
    class Meta:
        model = Bus
        fields = ['operator', 'registration_number', 'model', 'manufacturer', 'capacity', 'status', 'gps_device_id']
        widgets = {field: forms.TextInput(attrs={'class': 'form-control'}) for field in []}


class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = ['operator', 'user', 'license_number', 'license_expiry_date', 'phone_number', 'status', 'assigned_bus', 'assigned_route']
        widgets = {'license_expiry_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})}


class DriverCreateForm(forms.Form):
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput, label='Confirm password')
    operator = forms.ModelChoiceField(queryset=TransportOperator.objects.filter(is_active=True))
    license_number = forms.CharField(max_length=50)
    license_expiry_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    phone_number = forms.CharField(max_length=20)
    assigned_bus = forms.ModelChoiceField(queryset=Bus.objects.none(), required=False)
    assigned_route = forms.ModelChoiceField(queryset=Route.objects.none(), required=False)

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('That username is already in use.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('That email address is already in use.')
        return email

    def clean_password(self):
        password = self.cleaned_data['password']
        try:
            validate_password(password)
        except ValidationError as error:
            raise forms.ValidationError(error.messages)
        return password

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') and cleaned.get('confirm_password') and cleaned['password'] != cleaned['confirm_password']:
            self.add_error('confirm_password', 'The passwords do not match.')
        operator = cleaned.get('operator')
        bus = cleaned.get('assigned_bus')
        route = cleaned.get('assigned_route')
        if operator and bus and bus.operator_id != operator.id:
            self.add_error('assigned_bus', 'Choose a bus owned by the selected operator.')
        if operator and route and route.operator_id != operator.id:
            self.add_error('assigned_route', 'Choose a route managed by the selected operator.')
        return cleaned


class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = ['operator', 'route_code', 'name', 'origin', 'destination', 'description', 'is_active']


class BusStopForm(forms.ModelForm):
    class Meta:
        model = BusStop
        fields = ['name', 'address', 'latitude', 'longitude', 'description', 'is_active']


class RouteStopForm(forms.ModelForm):
    class Meta:
        model = RouteStop
        fields = ['direction', 'bus_stop', 'stop_order', 'distance_from_start_km']


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = [
            'route', 'bus', 'direction', 'weekday', 'departure_time',
            'effective_from', 'effective_until', 'verification_status',
            'source_name', 'source_url', 'is_active',
        ]


class FareForm(forms.ModelForm):
    class Meta:
        model = Fare
        fields = [
            'route', 'fare_type', 'amount', 'currency', 'effective_from',
            'effective_until', 'verification_status', 'source_name',
            'source_url', 'is_active',
        ]


class TripForm(forms.ModelForm):
    class Meta:
        model = Trip
        fields = ['bus', 'driver', 'route', 'direction', 'status', 'scheduled_for']
        widgets = {
            'scheduled_for': forms.DateTimeInput(
                attrs={'type': 'datetime-local', 'class': 'form-control'},
                format='%Y-%m-%dT%H:%M',
            ),
        }

    def clean(self):
        cleaned = super().clean()
        bus = cleaned.get('bus')
        driver = cleaned.get('driver')
        route = cleaned.get('route')
        if bus and driver and bus.operator_id != driver.operator_id:
            self.add_error('driver', 'The driver and bus must belong to the same operator.')
        if bus and route and bus.operator_id != route.operator_id:
            self.add_error('route', 'The route and bus must belong to the same operator.')
        return cleaned


class BusLocationForm(forms.ModelForm):
    class Meta:
        model = BusLocation
        fields = [
            'latitude', 'longitude', 'speed_kmh',
            'heading_degrees', 'accuracy_meters',
        ]
