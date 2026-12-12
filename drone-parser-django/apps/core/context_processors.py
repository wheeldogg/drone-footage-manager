from .feature_flags import FEATURES


def feature_flags(request):
    return {'features': FEATURES}
