from django import template
from apps.core.feature_flags import is_enabled

register = template.Library()


@register.simple_tag
def feature_enabled(flag_name):
    return is_enabled(flag_name)
