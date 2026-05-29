from django import forms

from apps.network.models import Post


class CreatePostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["content", "media"]
        widgets = {
            "content": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "No que você está pensando?",
                "class": "w-full resize-none bg-transparent text-gray-800 placeholder-gray-400 text-sm focus:outline-none",
            }),
            "media": forms.ClearableFileInput(attrs={
                "class": "hidden",
                "accept": "image/*,video/*",
            }),
        }
