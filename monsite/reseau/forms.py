from django import forms
from .models import Annonce, Cotisation, Commentaire
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profil, Message
from django import forms
import phonenumbers
from django.core.exceptions import ValidationError
class AnnonceForm(forms.ModelForm):
    class Meta:
        model = Annonce
        fields = ['titre', 'contenu', 'image', 'video', 'categorie']

class CommentaireForm(forms.ModelForm):
    class Meta:
        model = Commentaire
        fields = ['nom', 'texte']
        widgets = {
            'texte': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Votre commentaire...'}),
        }

class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class ProfilForm(forms.ModelForm):
    class Meta:
        model = Profil
        fields = ['photo', 'bio', 'telephone']
        widgets = {
            'telephone': forms.TextInput(attrs={'id': 'telephone'}),
        }

    def clean_telephone(self):
        numero = self.cleaned_data.get('telephone')
        try:
            parsed = phonenumbers.parse(numero, None)
            if not phonenumbers.is_valid_number(parsed):
                raise ValidationError("Numéro invalide.")
        except Exception:
            raise ValidationError("Numéro invalide.")
        return numero


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Écrivez un message…'})
        }
