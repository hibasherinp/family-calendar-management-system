from django.urls import path, include
from rest_framework.routers import DefaultRouter  
from .views import UserViewSet
from . import views,admin_views
from django.views.generic import TemplateView
from django.urls import path
from django.contrib.auth import views as auth_views


router = DefaultRouter()
router.register(r'User', UserViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
from django.urls import path
from . import views

urlpatterns = [

    path("", views.home, name="home"),
    path("register/<str:role>/", views.register_user, name='register_user'),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("manage-planner/", admin_views.manage_planner, name="manage_planner"),
    path("manage-planner/<int:planner_id>/approve/", admin_views.approve_planner, name="approve_planner"),
    path("manage-planner/<int:planner_id>/delete/", admin_views.delete_planner, name="delete_planner"),
    path('deactivate-user/<int:user_id>/', admin_views.deactivate_user, name='deactivate_user'),
    path('assign-role/<int:user_id>/', admin_views.assign_role, name='assign_role'),
    path("admin-dashboard/edit-profile/", views.admin_edit_profile, name="admin_edit_profile"),
    path("terms/", TemplateView.as_view(template_name="terms.html"), name="terms"),
    path("privacy/", TemplateView.as_view(template_name="privacy.html"), name="privacy"),
    path('pending-admins/', views.pending_admins, name='pending_admins'),
    path('approve-admin/<int:user_id>/', views.approve_admin, name='approve_admin'),
    path('delete-admin/<int:user_id>/', views.delete_admin, name='delete_admin'),
    path('block-admin/<int:user_id>/', views.block_admin, name='block_admin'),
    path('families/', views.families_overview, name='families_overview'),

  


    
    path('forgot-password/', 
         auth_views.PasswordResetView.as_view(
             template_name='forgot_password.html',
             email_template_name='emails/password_reset_email.html',
             subject_template_name='emails/password_reset_subject.txt',
             success_url='/forgot-password/done/'
         ), name='forgot_password'),

    path('forgot-password/done/', 
         auth_views.PasswordResetDoneView.as_view(
             template_name='forgot_password_done.html'
         ), name='password_reset_done'),

    path('reset/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(
             template_name='reset_password_confirm.html',
             success_url='/reset/done/'
         ), name='password_reset_confirm'),

    path('reset/done/', 
         auth_views.PasswordResetCompleteView.as_view(
             template_name='reset_password_complete.html'
         ), name='password_reset_complete'),




    
]   
