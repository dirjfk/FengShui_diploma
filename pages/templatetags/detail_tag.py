from django import template
from pages.models import Favorite

register = template.Library()


@register.simple_tag()
def check_favorite(user, pk_product):
    return Favorite.objects.filter(auth=user, product_id=pk_product).exists()

