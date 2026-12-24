from rest_framework.routers import DefaultRouter

from .api_views import PostViewSet

# The router generates /posts/ and /posts/<id>/ from the viewset.
router = DefaultRouter()
router.register('posts', PostViewSet, basename='api-post')

urlpatterns = router.urls
