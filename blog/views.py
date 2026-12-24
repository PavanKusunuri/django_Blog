from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView

from .models import Post


class AuthorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Only let the author of a post use the view."""

    def test_func(self):
        return self.get_object().author == self.request.user


class BlogListView(ListView):
    """Everybody's posts, newest first."""
    queryset = Post.objects.select_related('author').order_by('-id')
    template_name = 'home.html'


class UserBlogView(BlogListView):
    """One user's blog: only the posts they wrote."""

    def get_queryset(self):
        self.blog_owner = get_object_or_404(
            get_user_model(), username=self.kwargs['username'])
        return super().get_queryset().filter(author=self.blog_owner)

    def get_context_data(self, **kwargs):
        return super().get_context_data(blog_owner=self.blog_owner, **kwargs)


class BlogDetailView(DetailView):
    model = Post
    template_name = 'post_detail.html'


class BlogCreateView(LoginRequiredMixin, CreateView):
    model = Post
    template_name = 'post_new.html'
    fields = ['title', 'body']

    def form_valid(self, form):
        # The author is whoever is logged in, never something the form sends.
        form.instance.author = self.request.user
        return super().form_valid(form)


class BlogUpdateView(AuthorRequiredMixin, UpdateView):
    model = Post
    template_name = 'post_edit.html'
    fields = ['title', 'body']


class BlogDeleteView(AuthorRequiredMixin, DeleteView):
    model = Post
    template_name = 'post_delete.html'
    success_url = reverse_lazy('home')
