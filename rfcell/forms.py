from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Endereco, PerfilCliente


User = get_user_model()


class CadastroForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField(required=False)
    telefone = forms.CharField(max_length=20, required=False)
    cpf = forms.CharField(max_length=14, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
            "telefone",
            "cpf",
        )

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            PerfilCliente.objects.get_or_create(
                user=user,
                defaults={"telefone": self.cleaned_data.get("telefone", ""), "cpf": self.cleaned_data.get("cpf", "")},
            )
        return user


class EnderecoForm(forms.ModelForm):
    class Meta:
        model = Endereco
        fields = (
            "cep",
            "logradouro",
            "numero",
            "complemento",
            "bairro",
            "cidade",
            "uf",
            "principal",
        )


class AddCarrinhoForm(forms.Form):
    produto_id = forms.IntegerField(widget=forms.HiddenInput)
    variacao_id = forms.IntegerField(required=False, widget=forms.HiddenInput)
    quantidade = forms.IntegerField(min_value=1, initial=1)
