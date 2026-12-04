
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from chamados.models import Tecnico


class UsuarioTecnicoForm(UserCreationForm):
    """
    Formulário responsável pelo cadastro da conta de acesso
    do técnico no sistema.

    Herda de UserCreationForm para aproveitar as validações
    nativas de senha e a criptografia do Django.
    """

    first_name = forms.CharField(
        label='Primeiro nome',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Informe o primeiro nome',
        }),
    )

    last_name = forms.CharField(
        label='Sobrenome',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Informe o sobrenome',
        }),
    )

    email = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Informe o e-mail',
        }),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2',
        )

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Informe o nome de usuário',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Personaliza os campos de senha para utilização com Bootstrap.
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Informe uma senha',
        })

        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirme a senha',
        })


class UsuarioTecnicoUpdateForm(forms.ModelForm):
    """
    Formulário responsável pela edição dos dados da conta
    de acesso de um técnico.

    Não inclui campos de senha, pois a alteração dos dados
    cadastrais não deve exigir a criação de uma nova senha.
    """

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
        )

        labels = {
            'username': 'Nome de usuário',
            'first_name': 'Primeiro nome',
            'last_name': 'Sobrenome',
            'email': 'E-mail',
        }

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Informe o nome de usuário',
            }),

            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Informe o primeiro nome',
            }),

            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Informe o sobrenome',
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Informe o e-mail',
            }),
        }


class TecnicoForm(forms.ModelForm):
    """
    Formulário responsável pelo preenchimento dos dados profissionais
    de um técnico.

    Utiliza o ModelForm para gerar os campos automaticamente
    a partir do Model Tecnico.
    """

    class Meta:
        # Define qual Model será utilizado pelo formulário.
        model = Tecnico

        # Define os campos profissionais disponíveis no formulário.
        # O campo usuario será preenchido posteriormente pela View.
        fields = [
            'matricula',
            'telefone',
            'especialidade',
            'ativo',
        ]

        # Personaliza os campos para utilização com Bootstrap.
        widgets = {
            'matricula': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Informe a matrícula do técnico',
            }),

            'telefone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '(00) 00000-0000',
            }),

            'especialidade': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Instalação de fibra óptica',
            }),

            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }
