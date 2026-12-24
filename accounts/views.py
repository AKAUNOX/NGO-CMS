from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.urls import reverse
from django.db.models.functions import Lower
from django.conf import settings
from .forms import RegistrationForm, LoginForm, UserUpdateForm
from .models import Project, Blog, Media, Volunteer, ContactMessage, Donation
from .paypal_service import (
    create_paypal_order,
    capture_paypal_order,
    get_paypal_subscription_details,
    create_paypal_subscription,
)

User = get_user_model()
def role_required(allowed_roles):
    def decorator(view_func):
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)

            messages.error(request, "You do not have permission to access this page.")
            return redirect("dashboard")

        return wrapper
    return decorator


def register_view(request):

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)

            # Keep the account inactive until email verification.
            user.is_active = False
            user.status = "inactive"
            user.save()

            # Generate a verification token.
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)

            verification_path = reverse(
                "verify_email",
                kwargs={"uidb64": uid, "token": token}
            )

            verification_link = request.build_absolute_uri(
                verification_path
            )

            # Display the email in the terminal during development.
            send_mail(
                subject="Verify your NGO-CMS account",
                message=(
                    f"Hello {user.full_name},\n\n"
                    "Please click the link below to verify your account:\n\n"
                    f"{verification_link}\n\n"
                    "Thank you,\nNGO-CMS Team"
                ),
                from_email=None,
                recipient_list=[user.email],
                fail_silently=False,
            )

            messages.success(
                request,
                "Registration successful! Check the VS Code terminal "
                "for your email verification link."
            )

            return redirect("login")

    else:
        form = RegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


def verify_email_view(request, uidb64, token):

    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)

    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):

        user.is_active = True
        user.status = "active"
        user.save(update_fields=["is_active", "status"])

        messages.success(
            request,
            "Your email has been verified! You can now log in."
        )

        return redirect("login")

    messages.error(
        request,
        "The verification link is invalid or has expired."
    )

    return redirect("register")


def login_view(request):

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(request, "Login successful!")
            return redirect("dashboard")

    else:
        form = LoginForm(request)

    return render(request, "accounts/login.html", {"form": form})


@login_required
def dashboard_view(request):
    if request.user.role == "admin":
        return redirect("admin_dashboard")

    elif request.user.role == "volunteer":
        return redirect("volunteer_dashboard")

    elif request.user.role == "donor":
        return redirect("donor_dashboard")

    messages.error(request, "Invalid user role.")
    return redirect("login")


@role_required(["admin"])
def admin_dashboard_view(request):
    return render(request, "accounts/admin_dashboard.html")

@role_required(["admin"])
def admin_users_view(request):
    search_query = request.GET.get("search", "").strip()
    selected_role = request.GET.get("role", "")
    selected_status = request.GET.get("status", "")

    users = User.objects.all().annotate(
        role_lower=Lower("role")
    )

    if search_query:
        users = users.filter(
            Q(full_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(role_lower__contains=search_query.lower())
        )

    if selected_role:
        users = users.filter(role=selected_role)

    if selected_status:
        users = users.filter(status=selected_status)

    users = users.order_by("-created_at")

    return render(
        request,
        "accounts/admin_users.html",
        {
            "users": users,
            "search_query": search_query,
            "selected_role": selected_role,
            "selected_status": selected_status,
        }
    )

@role_required(["volunteer"])
def volunteer_dashboard_view(request):
    return render(request, "accounts/volunteer_dashboard.html")


@role_required(["donor"])
def donor_dashboard_view(request):
    print("LOGGED-IN USER:", request.user.id, request.user.email)

    return render(
        request,
        "accounts/donor_dashboard.html"
    )

def logout_view(request):

    logout(request)
    messages.success(request, "You have logged out successfully.")

    return redirect("login")


@role_required(["admin"])
def admin_user_detail_view(request, user_id):
    selected_user = User.objects.get(id=user_id)

    return render(
        request,
        "accounts/admin_user_detail.html",
        {"selected_user": selected_user}
    )


@role_required(["admin"])
def admin_edit_user_view(request, user_id):
    selected_user = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        form = UserUpdateForm(request.POST, instance=selected_user)

        if form.is_valid():
            form.save()
            messages.success(request, "User details updated successfully!")
            return redirect("admin_user_detail", user_id=selected_user.id)

    else:
        form = UserUpdateForm(instance=selected_user)

    return render(
        request,
        "accounts/admin_edit_user.html",
        {
            "form": form,
            "selected_user": selected_user
        }
    )

def home_view(request):
    return render(request, "accounts/home.html")

def about_view(request):
    return render(request, "accounts/about.html")
def our_work_view(request):
    return render(request, "accounts/our_work.html")
def projects_view(request):
    projects = Project.objects.all().order_by("-created_at")

    return render(
        request,
        "accounts/projects.html",
        {"projects": projects}
    )
def media_view(request):
    media_items = Media.objects.filter(
        is_published=True
    ).order_by("-created_at")

    return render(
        request,
        "accounts/media.html",
        {"media_items": media_items}
    )
def get_involved_view(request):

    if request.method == "POST":
        Volunteer.objects.create(
            full_name=request.POST.get("full_name", "").strip(),
            email=request.POST.get("email", "").strip(),
            phone=request.POST.get("phone", "").strip(),
            skills=request.POST.get("skills", "").strip(),
            availability=request.POST.get("availability", "").strip(),
            message=request.POST.get("message", "").strip(),
        )

        messages.success(
            request,
            "Your volunteer application has been submitted successfully!"
        )

        return redirect("get_involved")

    return render(request, "accounts/get_involved.html")
def blog_view(request):
    blogs = Blog.objects.filter(is_published=True).order_by("-created_at")

    return render(
        request,
        "accounts/blog.html",
        {"blogs": blogs}
    )
def contact_view(request):
    if request.method == "POST":
        ContactMessage.objects.create(
            full_name=request.POST.get("full_name", "").strip(),
            email=request.POST.get("email", "").strip(),
            subject=request.POST.get("subject", "").strip(),
            message=request.POST.get("message", "").strip(),
         )
        messages.success(
            request,
            "Your message has been sent successfully!"
        )

        return redirect("contact")

    return render(request, "accounts/contact.html")


def donate_view(request):
    if request.method == "POST":
        try:
            selected_project = request.POST.get("project")
            donation_type = request.POST.get(
                "donation_type", "One-Time"
            )

            if donation_type not in ["One-Time", "Monthly"]:
                messages.error(request, "Invalid donation type.")
                return redirect("donate")

            donation_amount = (
                "5.00" if donation_type == "Monthly"
                else request.POST.get("amount")
            )

            donation = Donation.objects.create(
                user=request.user if request.user.is_authenticated else None,
                full_name=request.POST.get("full_name", "").strip(),
                email=request.POST.get("email", "").strip(),
                amount=donation_amount,
                donation_type=donation_type,
                project=(
                    Project.objects.filter(id=selected_project).first()
                    if selected_project else None
                ),
                payment_status="Pending",
            )

            if donation_type == "Monthly":
                plan_id = settings.PAYPAL_SUBSCRIPTION_PLAN_ID

                subscription = create_paypal_subscription(plan_id)

                donation.paypal_subscription_id = subscription["id"]
                donation.save()

                approval_url = next(
                    link["href"]
                    for link in subscription["links"]
                    if link["rel"] == "approve"
                )

                return redirect(approval_url)

            paypal_order = create_paypal_order(donation.amount)

            donation.payment_id = paypal_order["id"]
            donation.save()

            approval_url = next(
                link["href"]
                for link in paypal_order["links"]
                if link["rel"] == "approve"
            )

            return redirect(approval_url)

        except Exception as e:
            print("PAYPAL ERROR:", repr(e))
            messages.error(
                request,
                f"Unable to start PayPal payment: {e}"
            )
            return redirect("donate")

    return render(
        request,
        "accounts/donate.html",
        {"projects": Project.objects.all()}
    )

def paypal_success_view(request):
    order_id = request.GET.get("token")

    if not order_id:
        messages.error(request, "PayPal payment information is missing.")
        return redirect("donate")

    try:
        donation = Donation.objects.get(payment_id=order_id)

        if donation.payment_status == "Paid":
            messages.success(request, "Your donation is already confirmed.")
            return redirect("donate")

        result = capture_paypal_order(order_id)

        if result.get("status") == "COMPLETED":
            capture = result["purchase_units"][0]["payments"]["captures"][0]
            captured_amount = capture["amount"]["value"]
            captured_currency = capture["amount"]["currency_code"]

            if (
                captured_amount == f"{donation.amount:.2f}"
                and captured_currency == "USD"
                and capture.get("status") == "COMPLETED"
            ):
                donation.payment_status = "Paid"
                donation.save()

                messages.success(
                    request,
                    "Your donation payment was successful. Thank you!"
                )
            else:
                messages.error(
                    request,
                    "Payment verification failed. Please contact support."
                )
        else:
            messages.error(request, "PayPal has not confirmed your payment.")

    except Donation.DoesNotExist:
        messages.error(request, "Donation record not found.")
    except Exception as e:
        print("PAYPAL PAYMENT ERROR:", str(e))
        messages.error(
        request,
        "Unable to verify your payment. Please contact support."
    )

    return redirect("donate")
def paypal_cancel_view(request):
    messages.warning(request, "You cancelled the PayPal payment.")
    return redirect("donate")


def paypal_subscription_success_view(request):
    subscription_id = request.GET.get("subscription_id")

    if not subscription_id:
        messages.error(request, "Subscription ID is missing.")
        return redirect("donate")

    try:
        donation = Donation.objects.get(
            paypal_subscription_id=subscription_id
        )

        subscription = get_paypal_subscription_details(subscription_id)
        status = subscription.get("status")

        if status == "ACTIVE":
            donation.subscription_status = "ACTIVE"
            donation.payment_status = "Pending"
            donation.save()

            messages.success(
                request,
                "Your monthly PayPal subscription is active!"
            )

        else:
            donation.subscription_status = status or "Unknown"
            donation.save()

            messages.warning(
                request,
                f"Subscription status: {status}"
            )

    except Donation.DoesNotExist:
        messages.error(
            request,
            "Monthly donation record not found."
        )

    except Exception as e:
        print("PAYPAL SUBSCRIPTION ERROR:", repr(e))
        messages.error(
            request,
            "Unable to verify your monthly subscription."
        )

    return redirect("donate")


@login_required
def donation_history_view(request):
    donations = Donation.objects.filter(
        user=request.user
    ).order_by("-created_at")

    print("HISTORY USER ID:", request.user.id)
    print("HISTORY USER EMAIL:", request.user.email)
    print("DONATIONS FOUND:", donations.count())

    return render(
        request,
        "accounts/donation_history.html",
        {"donations": donations}
    )
def api_documentation_view(request):
    return render(request, "accounts/api_documentation.html")
