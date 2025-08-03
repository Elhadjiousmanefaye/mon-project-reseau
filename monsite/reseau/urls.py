from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('ajouter/', views.ajouter_annonce, name='ajouter_annonce'),
    path('annonce/<int:annonce_id>/', views.detail_annonce, name='detail_annonce'),
    path('annonce/<int:annonce_id>/like/', views.like_annonce, name='like_annonce'),
    path('register/', views.register, name= 'register'),
    path('logout/', auth_views.LogoutView.as_view(next_page='accueil'), name='logout'),
    path('annonce/<int:annonce_id>/commenter/', views.detail_annonce, name='commenter_annonce'),
    path('profil/', views.profil_utilisateur, name='profil_utilisateur'),
    path('annonce/<int:annonce_id>/modifier/', views.modifier_annonce, name='modifier_annonce'),
    path('annonce/<int:annonce_id>/supprimer/', views.supprimer_annonce, name='supprimer_annonce'),
    path('profil/modifier/', views.modifier_profil, name='modifier_profil'),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/count', views.check_notifications, name='notification_count'),
    path('notifications/api/', views.notification_list_api, name='notifications_api'),
    path('nettoyer-notifications/', views.nettoyer_notifications, name='nettoyer_notifications'),
    path('annonces/', views.liste_annonces, name='liste_annonces'),
    path('send_friend_request/<int:user_id>/', views.send_friend_request, name='send_friend_request'),
    path('friend_requests/', views.friend_requests_view, name='invitations'),
    path('mes_amis/', views.user_friends, name='user_friends'),
    path('profil/<int:user_id>/', views.profil_utilisateur, name='profil_utilisateur'),
    path('utilisateurs/', views.liste_utilisateurs, name='liste_utilisateurs'),
    path('envoyer_invitation/<int:user_id>/', views.envoyer_invitation, name='envoyer_invitation'),
    path('accept_friend_request/<int:invitation_id>/', views.accepter_invitation, name='accept_friend_request'),
    path('profil/<int:user_id>/', views.user_friends, name='friend_profil_utilisateur'),
    path('conversation/<int:user_id>/', views.conversation, name='conversation'),
    path('conversations/', views.mes_conversations, name='mes_conversations'),
    path('messages/non_lus/', views.notifications_messages, name='messages_non_lus'),
     path('messages/non_lus/', views.messages_non_lus_api, name='messages_non_lus_api'),

]