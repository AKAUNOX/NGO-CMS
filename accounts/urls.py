
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from . import api_views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("about/", views.about_view, name="about"),
    path("our-work/", views.our_work_view, name="our_work"),
    path("projects/", views.projects_view, name="projects"),
    path("gallery/", views.media_view, name="media"), 
    path("get-involved/", views.get_involved_view, name="get_involved"),
    path("blog/", views.blog_view, name="blog"),
    path("contact/", views.contact_view, name="contact"),
    path("donate/", views.donate_view, name="donate"),
    path("donate/success/", views.paypal_success_view, name="paypal_success"),
    path("donate/cancel/", views.paypal_cancel_view, name="paypal_cancel"),
    path(
    "donate/subscription/success/",
    views.paypal_subscription_success_view,
    name="paypal_subscription_success",
    ),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("admin-dashboard/", views.admin_dashboard_view, name="admin_dashboard"),
    path("admin-users/", views.admin_users_view, name="admin_users"),
    path(
    "admin-users/<int:user_id>/",
    views.admin_user_detail_view,
    name="admin_user_detail"
),
    path(
    "admin-users/<int:user_id>/edit/",
    views.admin_edit_user_view,
    name="admin_edit_user"
),
    path("volunteer-dashboard/", views.volunteer_dashboard_view, name="volunteer_dashboard"),
    path("donor-dashboard/", views.donor_dashboard_view, name="donor_dashboard"),
    path("donation-history/", views.donation_history_view, name="donation_history"),
    path("logout/", views.logout_view, name="logout"),

    path(
        "verify-email/<uidb64>/<token>/",
        views.verify_email_view,
        name="verify_email"
    ),

    # Forgot Password
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="accounts/password_reset.html",
            email_template_name="accounts/password_reset_email.html",
            subject_template_name="accounts/password_reset_subject.txt",
            success_url="/password-reset/done/"
        ),
        name="password_reset"
    ),

    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="accounts/password_reset_done.html"
        ),
        name="password_reset_done"
    ),

    path(
        "password-reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="accounts/password_reset_confirm.html",
            success_url="/password-reset/complete/"
        ),
        name="password_reset_confirm"
    ),

    path(
        "password-reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="accounts/password_reset_complete.html"
        ),
        name="password_reset_complete"
    ),
        # REST API URLs
    path("api/projects/", api_views.ProjectListAPI.as_view(), name="api_projects"),
    path("api/blogs/", api_views.BlogListAPI.as_view(), name="api_blogs"),
    path("api/media/", api_views.MediaListAPI.as_view(), name="api_media"),
    path("api/volunteers/", api_views.VolunteerCreateAPI.as_view(), name="api_volunteers"),
    path("api/contact/", api_views.ContactMessageCreateAPI.as_view(), name="api_contact"),
    path("developers/api-docs/", views.api_documentation_view, name="api_documentation"),
]
