from rest_framework import permissions, viewsets

from .models import Post
from .permissions import IsAuthorOrReadOnly
from .serializers import PostSerializer


class PostViewSet(viewsets.ModelViewSet):
    """List, create, retrieve, update and delete posts.

    Add ?author=<username> to the list to get one user's blog.
    """
    serializer_class = PostSerializer
    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly,  # log in to create
        IsAuthorOrReadOnly,                     # own the post to change it
    ]

    def get_queryset(self):
        queryset = Post.objects.select_related('author').order_by('-id')
        author = self.request.query_params.get('author')
        if author:
            queryset = queryset.filter(author__username=author)
        return queryset

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
