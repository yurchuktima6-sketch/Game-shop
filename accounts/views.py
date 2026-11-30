from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from orders.models import Order
from .forms import UserRegistrationForm
from .models import Profile


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('accounts:profile')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    orders = (Order.objects.filter(user=request.user)
              .prefetch_related('items__product').order_by('-created'))
    user_profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user = request.user
        # Беремо значення з POST лише якщо поле реально прийшло у формі,
        # інакше залишаємо старе (раніше gamer_tag/bio/платформа затиралися)
        for field in ('first_name', 'last_name', 'email', 'phone', 'gamer_tag'):
            if field in request.POST:
                setattr(user, field, request.POST[field].strip())
        user.save()

        for field in ('bio', 'favorite_platform'):
            if field in request.POST:
                setattr(user_profile, field, request.POST[field].strip())
        user_profile.save()

        return redirect('accounts:profile')

    context = {
        'orders': orders,
        'user_profile': user_profile,
    }
    return render(request, 'accounts/profile.html', context)