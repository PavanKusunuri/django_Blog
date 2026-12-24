from rest_framework import serializers

from .models import Post


class PostSerializer(serializers.ModelSerializer):
    """Converts Post objects to JSON, and validates JSON sent by clients."""

    # Show the username instead of the id. Read-only, so a client can't
    # publish a post under someone else's name.
    author = serializers.ReadOnlyField(source='author.username')

    class Meta:
        model = Post
        fields = ['id', 'title', 'body', 'author']
