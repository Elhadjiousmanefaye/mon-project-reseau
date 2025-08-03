from django.shortcuts import render, redirect,  get_object_or_404
from django.http import HttpResponse, JsonResponse, HttpResponseForbidden, HttpResponseRedirect
from .models import Annonce, Cotisation, Commentaire, Like, Profil, Notification,  FriendRequest, Friendship
from django.contrib.auth.decorators import login_required
from .forms import AnnonceForm, CommentaireForm, InscriptionForm, ProfilForm
from django.contrib.auth import login
from django.core.paginator import Paginator
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.http import HttpResponse
from django.contrib.admin.views.decorators import staff_member_required
from .models import Notification  # adapte le chemin
from django.db.models import Q
from django.views.decorators.http import require_POST
from .models import Invitation
from .models import Message
from .forms import MessageForm
# Create your views here.

def accueil(request):
    annonces = Annonce.objects.all().order_by('-date_pub')
    notif_non_lues = 0
    if request.user.is_authenticated:
        notif_non_lues = request.user.notifications.filter(is_read=False).count()

    return render(request, 'reseau/accueil.html', {
        'notif_non_lues': notif_non_lues, 'annonces':annonces
        # autres variables à passer au template
    })


    return render(request, 'reseau/accueil.html', {'annonces':annonces})

#Annoncevues

def ajouter_annonce(request):
    if request.method == 'POST':
        form = AnnonceForm(request.POST, request.FILES)
        if form.is_valid():
            annonce = form.save(commit=False)
            annonce.auteur = request.user  # ← Lier l’annonce à l’auteur connecté
            annonce.save()
            return redirect('accueil')
    else:
        form = AnnonceForm()

    return render(request, 'reseau/ajouter_annonce.html', {'form': form})


def detail_annonce(request, annonce_id):
    annonce = get_object_or_404(Annonce, id=annonce_id)
    annonce.vues += 1
    annonce.save()

    commentaires = annonce.commentaires.all().order_by('-date')

    if request.method == 'POST':
        form = CommentaireForm(request.POST)
        if form.is_valid():
            commentaire = form.save(commit=False)
            commentaire.annonce = annonce
            commentaire.save()
            return redirect('detail_annonce', annonce_id=annonce.id)
    else:
        form = CommentaireForm()

        if annonce.auteur != request.user:
            Notification.objects.create(
                user=annonce.auteur,
                message=f"{request.user.username} a commenter votre annonce : {annonce.titre}",
                url=request.build_absolute_uri(annonce.get_absolute_url())
            )

    return render(request, 'reseau/detail_annonce.html', {
        'annonce': annonce,
        'form': form,
        'commentaires': commentaires
    })

@login_required
def like_annonce(request, annonce_id):
    annonce = get_object_or_404(Annonce, id=annonce_id)
    if request.user in annonce.likes.all():
        annonce.likes.remove(request.user)  # Toggle (dislike)
    else:
        annonce.likes.add(request.user)     # Like

    if annonce.auteur != request.user:
        Notification.objects.create(
            user=annonce.auteur,
            message=f"{request.user.username} a liké votre annonce : {annonce.titre}",
            url=request.build_absolute_uri(annonce.get_absolute_url())
        )

    return redirect('detail_annonce', annonce_id=annonce.id)

def register(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('accueil')
    else:
        form = InscriptionForm()



    return render(request, 'registration/register.html', {'form': form})

@login_required()
def profil_utilisateur(request, user_id):
    utilisateur = get_object_or_404(User, id=user_id)
    profil = get_object_or_404(Profil, user=utilisateur)
    annonces = Annonce.objects.filter(auteur=utilisateur)

    return render(request, 'reseau/profil.html', {
        'utilisateur': utilisateur,
        'profil': profil,
        'annonces': annonces
    })



@login_required()
def modifier_annonce(request, annonce_id):
    annonce = get_object_or_404(Annonce, id= annonce_id, auteur=request.user)

    if annonce.auteur != request.user:
        return HttpResponseForbidden("vous n'etes pas autoriser a modifier cette annonce ")

    if request.method == 'POST':
        form = AnnonceForm(request.POST, request.FILES, instance=annonce)
        if form.is_valid():
            form.save()
            return redirect('profil_utilisateur')
    else:
        form = AnnonceForm(instance=annonce)

    messages.success(request, "Annonce modifiée avec succès !")
    return render(request, 'reseau/modifier_annonce.html', {'form': form})


@login_required()
def supprimer_annonce(request, annonce_id):
    annonce = get_object_or_404(Annonce, id=annonce_id, auteur=request.user)
    if annonce.auteur != request.user:
        return HttpResponseForbidden("vous n'etes pas autoriser a modifier cette annonce ")
    if request.method == 'POST':
        annonce.delete()
        return redirect('profil_utilisateur')

    return render(request, 'reseau/supprimer_annonce.html', {'annonce': annonce})

@login_required
def modifier_profil(request):
    profil, created = Profil.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfilForm(request.POST, request.FILES, instance=profil)
        if form.is_valid():
            form.save()
            return redirect('profil_utilisateur', user_id=request.user.id)
    else:
        form = ProfilForm(instance=profil)

    return render(request, 'reseau/modifier_profil.html', {'form': form, 'profil': profil})

@login_required
def notifications(request):
    notifs = request.user.notifications.all().order_by('-created_at')
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, 'reseau/notifications.html', {'notifications': notifs})


@login_required()
def check_notifications(request):
    count = request.user.notifications.filter(is_read=False).count()
    return JsonResponse({' notif_non_lues': count})


@login_required
def notification_list_api(request):
    notifications = request.user.notifications.order_by('-created_at')[:5]  # dernières 5 notifications
    data = [
        {
            'id': n.id,
            'message': n.message,  # ou n.content, selon ton modèle
            'is_read': n.is_read,
            'url': n.url or "#"
        }
        for n in notifications
    ]
    # Marquer comme lues
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return JsonResponse({'notifications': data})

@staff_member_required
def nettoyer_notifications(request):
    seuil = timezone.now() - timedelta(days=1)
    anciennes = Notification.objects.filter(created_at__lt=seuil)
    count = anciennes.count()
    anciennes.delete()
    messages.success(request, f"{count} notifications supprimées.")
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))



def liste_annonces(request):
    query = request.GET.get('q', '')  # Récupère le mot-clé
    annonces = Annonce.objects.all()

    if query:
        annonces = annonces.filter(
            Q(titre__icontains=query) |
            Q(contenu__icontains=query)
        )

    context = {
        'annonces': annonces,
        'query': query
    }
    return render(request, 'reseau/accueil.html', context)

#gestion de demande d'amis


@login_required
def send_friend_request(request, user_id):
    to_user = get_object_or_404(User, id=user_id)
    if request.user != to_user:
        FriendRequest.objects.get_or_create(from_user=request.user, to_user=to_user)
    return redirect('profil_utilisateur', user_id=to_user.id)





@login_required
def accepter_invitation(request, invitation_id):
    invitation = get_object_or_404(Invitation, id=invitation_id, destinataire=request.user)

    if invitation.statut == 'en_attente':
        invitation.statut = 'accepte'
        invitation.save()

        # Ajouter l'ami réciproquement
        profil_expediteur = invitation.expediteur.profil
        profil_destinataire = invitation.destinataire.profil

        profil_expediteur.amis.add(profil_destinataire)
        profil_destinataire.amis.add(profil_expediteur)

    return redirect('liste_utilisateurs')  # Change si ton nom de vue est différent
@login_required
def friend_requests_view(request):
    invitations = Invitation.objects.filter(destinataire=request.user, statut='en_attente')
    received = FriendRequest.objects.filter(to_user=request.user, is_accepted=False)
    return render(request, 'reseau/friend_requests.html', {'received': received, 'invitations': invitations})


@login_required
def liste_utilisateurs(request):
    utilisateurs = User.objects.exclude(id=request.user.id)
    return render(request, 'reseau/liste_utilisateurs.html', {'utilisateurs': utilisateurs})


from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Invitation, Profil
from django.contrib.auth.models import User

@require_POST
@login_required
def envoyer_invitation(request, user_id):
    destinataire = get_object_or_404(User, id=user_id)

    # Ne pas envoyer à soi-même
    if destinataire == request.user:
        messages.warning(request, "Vous ne pouvez pas vous envoyer une invitation.")
        return redirect('liste_utilisateurs')

    # Vérifie que le destinataire a un profil
    if not hasattr(destinataire, 'profil'):
        messages.warning(request, "Cet utilisateur n'a pas encore de profil.")
        return redirect('liste_utilisateurs')

    # Déjà amis ?
    if destinataire.profil in request.user.profil.amis.all():
        messages.info(request, "Vous êtes déjà amis.")
        return redirect('liste_utilisateurs')

    # Invitation déjà envoyée ?
    invitation_existante = Invitation.objects.filter(
        expediteur=request.user,
        destinataire=destinataire
    ).exclude(statut='refusee')  # refusée = autorisé à renvoyer

    if invitation_existante.exists():
        messages.info(request, "Une invitation est déjà en cours.")
        return redirect('liste_utilisateurs')

    # Créer la nouvelle invitation
    Invitation.objects.create(
        expediteur=request.user,
        destinataire=destinataire
    )

    messages.success(request, "Invitation envoyée avec succès.")
    return redirect('liste_utilisateurs')

@login_required
def conversation(request, user_id):
    ami = get_object_or_404(User, id=user_id)
    messages = Message.objects.filter(
        (Q(sender=request.user, receiver=ami) |
         Q(sender=ami, receiver=request.user))
    ).order_by('timestamp')

    if request.method == 'POST':
        form = MessageForm(request.POST, request.FILES)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            message.receiver = ami
            message.save()
            return redirect('conversation', user_id=ami.id)
    else:
        form = MessageForm()

    return render(request, 'reseau/conversation.html', {'ami': ami, 'messages': messages, 'form': form})

@login_required
def user_friends(request):
    profil = request.user.profil
    friends = profil.amis.all()
    return render(request, 'reseau/friends.html', {'friends': friends})


@login_required
def mes_conversations(request):
    messages = Message.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).order_by('-timestamp')

    conversations = {}
    for msg in messages:
        autre = msg.receiver if msg.sender == request.user else msg.sender
        if autre not in conversations:
            conversations[autre] = msg  # dernier message échangé
    messages.filter(receiver=request.user, lu=False).update(lu=True)
    return render(request, 'reseau/mes_conversation.html', {'conversations': conversations})

def notifications_messages(request):
    if request.user.is_authenticated:
        non_lus = Message.objects.filter(receiver=request.user, lu=False).count()
        return JsonResponse({'non_lus': non_lus})
    return JsonResponse({'non_lus': 0})



@login_required
def messages_non_lus_api(request):
    count = Message.objects.filter(receiver=request.user, lu=False).count()
    return JsonResponse({'non_lus': count})