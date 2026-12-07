from django import forms
from django.db.models import Q

from chamados.models import Cliente, Plano


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = [
            'nome',
            'cpf',
            'email',
            'telefone',
            'endereco',
            'bairro',
            'cidade',
            'plano',
        ]
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome completo do cliente'}),
            'cpf': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '000.000.000-00', 'maxlength': '14'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'cliente@exemplo.com'}),
            'telefone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '(00) 00000-0000', 'maxlength': '20'}),
            'endereco': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Rua, número e complemento'}),
            'bairro': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Bairro'}),
            'cidade': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cidade'}),
            'plano': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.plano_id:
            self.fields['plano'].queryset = Plano.objects.filter(
                Q(ativo=True) | Q(pk=self.instance.plano_id)
            )
        else:
            self.fields['plano'].queryset = Plano.objects.filter(ativo=True)

        self.fields['plano'].empty_label = "Selecione um plano..."

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            return email.strip()
        return None