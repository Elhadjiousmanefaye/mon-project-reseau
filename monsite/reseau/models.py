from django.db import models
from django.contrib.auth.models import User
from django_countries.fields import CountryField
from django.utils import timezone
from django.urls import reverse
# Create your models here.

class Annonce(models.Model):
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    image = models.ImageField(upload_to='images/', blank=True, null=True)
    video = models.FileField(upload_to='videos/', blank=True, null=True)
    date_pub = models.DateTimeField(auto_now_add=True)
    vues = models.PositiveIntegerField(default=0)
    likes = models.ManyToManyField(User, related_name='likes', blank=True)
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='annonces')
    categorie = models.CharField(max_length=100, choices=[
        ('emploi', 'Emploi'),
        ('vente', 'Vente'),
        ('evenement', 'Événement'),
        ('autre', 'Autre'),
    ])
    def nombre_likes(self):
        return self.likes.count()

    def get_absolute_url(self):
        return reverse('detail_annonce', args=[self.id])

    def __str__(self):
        return self.titre

class Cotisation(models.Model):
    montant = models.DecimalField(max_digits=8, decimal_places=2)
    date = models.DateField()
    membre = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.membre} a paye {self.montant}"

class Commentaire(models.Model):
    annonce = models.ForeignKey('Annonce', on_delete=models.CASCADE, related_name='commentaires')
    nom = models.CharField(max_length=100)
    texte = models.TextField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nom} - {self.annonce.titre}"

class Like(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    annonce = models.ForeignKey(Annonce, on_delete=models.CASCADE, related_name='llikes')

    class Meta:
        unique_together = ('utilisateur', 'annonce')

    def __str__(self):
        return f"{self.utilisateur.username} aime {self.annonce.titre}"

class Profil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    amis = models.ManyToManyField('self', symmetrical=True, blank=True)
    photo = models.ImageField(upload_to='profils/', null=True, blank=True)
    bio = models.TextField(blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    pays = CountryField(blank_label='(choisir un pays)', default='CA')
    def __str__(self):
        return f"Profil de {self.user.username}"

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    url = models.URLField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.message[:20]}"

#relation d'amitie

class FriendRequest(models.Model):
    from_user = models.ForeignKey(User, related_name='sent_requests', on_delete=models.CASCADE)
    to_user = models.ForeignKey(User, related_name='received_requests', on_delete=models.CASCADE)
    is_accepted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('from_user', 'to_user')

    def __str__(self):
        return f"{self.from_user} ➡️ {self.to_user}"

class Friendship(models.Model):
    user1 = models.ForeignKey(User, related_name='friends1', on_delete=models.CASCADE)
    user2 =  models.ForeignKey(User, related_name='friends2', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user1', 'user2')


    def __str__(self):
        return f"{self.user1} 🤝 {self.user2}"




class Message(models.Model):
    sender = models.ForeignKey(User, related_name='messages_envoyes', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='messages_recus', on_delete=models.CASCADE)
    content = models.TextField(blank=True)
    file = models.FileField(upload_to='messages/fichiers/', blank=True, null=True)
    image = models.ImageField(upload_to='messages/images/', blank=True, null=True)
    video = models.FileField(upload_to='messages/videos/', blank=True, null=True)
    contact_name = models.CharField(max_length=100, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    audio = models.FileField(upload_to='messages/audio/', blank=True, null=True)
    lu = models.BooleanField(default=False)


    def __str__(self):
        return f"{self.sender.username}: {self.content[:20]}"
class Invitation(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('accepte', 'Acceptée'),
        ('refuse', 'Refusée'),
    ]

    expediteur = models.ForeignKey(User, related_name='invitations_envoyees', on_delete=models.CASCADE)
    destinataire = models.ForeignKey(User, related_name='invitations_recues', on_delete=models.CASCADE)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    date_envoi = models.DateTimeField(auto_now_add=True)
