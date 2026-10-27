from django import forms


class CheckoutForm(forms.Form):
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com', 'autocomplete': 'email'}),
    )
    first_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'First name', 'autocomplete': 'given-name'}),
    )
    last_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Last name', 'autocomplete': 'family-name'}),
    )
    address = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={'placeholder': 'Street address', 'autocomplete': 'street-address'}),
    )
    city = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'City', 'autocomplete': 'address-level2'}),
    )
    postal_code = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'placeholder': 'Postal code', 'autocomplete': 'postal-code'}),
    )
    phone = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'placeholder': '+855', 'autocomplete': 'tel', 'type': 'tel'}),
    )
    notes = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.Textarea(attrs={'placeholder': 'Delivery notes or special instructions (optional)', 'rows': 3}),
    )


class OrderTrackingForm(forms.Form):
    order_id = forms.UUIDField(
        label='Order ID',
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. 550e8400-e29b-41d4-a716-446655440000',
            'class': 'form-control form-control-lg',
            'autocomplete': 'off',
        }),
    )
    email = forms.EmailField(
        label='Email address',
        max_length=254,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Email used at checkout',
            'class': 'form-control form-control-lg',
            'autocomplete': 'email',
        }),
    )
